"""Tests du domaine serveur : CP-05, CP-06, CP-07, CP-09."""
import inspect

import pytest

from server import interactions, social
from server.accounts import AccountService
from server.auth import TokenService
from server.errors import (InvalidState, NotFound, PermissionDenied, RateLimited,
                           ValidationFailed)
from server.interactions import InteractionService
from server.missions import MissionService
from server.social import SocialService
from server.store import Principal, Store


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture
def world():
    clock = Clock()
    counter = iter(range(1, 10_000))
    store = Store(clock=clock, ids=lambda: f"id{next(counter)}")
    accounts, missions = AccountService(store), MissionService(store)
    soc = SocialService(store)
    inter = InteractionService(store, soc)
    p1 = accounts.register_parent("Parent Un")
    p2 = accounts.register_parent("Parent Deux")
    c1 = accounts.create_child(p1, "Lina")
    c2 = accounts.create_child(p2, "Noah")
    return dict(clock=clock, store=store, accounts=accounts, missions=missions, social=soc,
                inter=inter, p1=p1, p2=p2, c1=c1, c2=c2)


def make_friends(w):
    code = w["store"].children[w["c2"].id].friend_code
    friendship = w["social"].request_friendship(w["c1"], code)
    w["social"].approve_friendship(w["p1"], friendship.id)
    w["social"].approve_friendship(w["p2"], friendship.id)
    return friendship


# ---------- comptes ----------
@pytest.mark.parametrize("bad", ["ab", "x" * 21, "jean@mail.com", "0612345678", "www.site", "a<b>c"])
def test_pseudonym_rejects_contact_data_and_bad_shape(world, bad):
    with pytest.raises(ValidationFailed):
        world["accounts"].create_child(world["p1"], bad)


def test_child_cannot_create_child(world):
    with pytest.raises(PermissionDenied):
        world["accounts"].create_child(world["c1"], "Intrus")


def test_child_limit(world):
    for i in range(5):
        world["accounts"].create_child(world["p1"], f"Enfant{i}")
    with pytest.raises(InvalidState):
        world["accounts"].create_child(world["p1"], "Trop")


def test_only_parent_changes_visit_policy(world):
    with pytest.raises(PermissionDenied):
        world["accounts"].set_visit_policy(world["c1"], world["c1"].id, "closed")
    with pytest.raises(PermissionDenied):
        world["accounts"].set_visit_policy(world["p2"], world["c1"].id, "closed")
    world["accounts"].set_visit_policy(world["p1"], world["c1"].id, "closed")
    assert world["store"].children[world["c1"].id].visit_policy == "closed"


def test_house_edit_rights_never_given_to_visitors(world):
    acc = world["accounts"]
    assert acc.can_edit_house(world["c1"], world["c1"].id)
    assert acc.can_edit_house(world["p1"], world["c1"].id)
    assert not acc.can_edit_house(world["c2"], world["c1"].id)
    assert not acc.can_edit_house(world["p2"], world["c1"].id)


# ---------- jetons ----------
def test_token_roundtrip_expiry_and_tamper(world):
    tokens = TokenService(b"0123456789abcdef-secret", world["clock"])
    token = tokens.issue(world["c1"], ttl=60)
    assert tokens.verify(token) == world["c1"]
    forged = token[:-2] + ("AA" if not token.endswith("AA") else "BB")
    with pytest.raises(PermissionDenied):
        tokens.verify(forged)
    with pytest.raises(PermissionDenied):
        tokens.verify("pas-un-jeton")
    world["clock"].t += 61
    with pytest.raises(PermissionDenied):
        tokens.verify(token)
    with pytest.raises(ValueError):
        tokens.issue(world["c1"], ttl=999999)


# ---------- missions et récompenses (CP-07, CP-09) ----------
def test_mission_flow_grants_permanent_reward_once(world):
    m = world["missions"]
    mission = m.create(world["p1"], world["c1"].id, "Ranger sa chambre", "sofa_blue")
    m.submit(world["c1"], mission.id)
    assert m.inventory(world["c1"].id) == frozenset()  # rien avant validation
    m.review(world["p1"], mission.id, approve=True)
    assert m.inventory(world["c1"].id) == frozenset({"sofa_blue"})
    with pytest.raises(InvalidState):
        m.review(world["p1"], mission.id, approve=True)  # pas de double attribution
    assert len(world["store"].reward_grants) == 1


def test_client_cannot_grant_or_validate_own_mission(world):
    m = world["missions"]
    mission = m.create(world["p1"], world["c1"].id, "Arroser la plante", "plant_fern")
    m.submit(world["c1"], mission.id)
    with pytest.raises(PermissionDenied):
        m.review(world["c1"], mission.id, approve=True)
    with pytest.raises(PermissionDenied):
        m.review(world["p2"], mission.id, approve=True)  # un autre parent non plus
    assert m.inventory(world["c1"].id) == frozenset()


def test_only_assigned_child_submits_and_only_parent_creates(world):
    m = world["missions"]
    with pytest.raises(PermissionDenied):
        m.create(world["c1"], world["c1"].id, "Mission auto", "sofa_blue")
    with pytest.raises(PermissionDenied):
        m.create(world["p2"], world["c1"].id, "Mission voisin", "sofa_blue")
    mission = m.create(world["p1"], world["c1"].id, "Faire ses devoirs", "roof_red")
    with pytest.raises(PermissionDenied):
        m.submit(world["c2"], mission.id)
    with pytest.raises(ValidationFailed):
        m.submit(world["c1"], mission.id, proof_kind="un texte libre")


def test_rejected_mission_can_be_resubmitted_and_unknown_reward_refused(world):
    m = world["missions"]
    with pytest.raises(ValidationFailed):
        m.create(world["p1"], world["c1"].id, "Mission", "reward_inconnue")
    mission = m.create(world["p1"], world["c1"].id, "Ranger le salon", "garden_bed")
    m.submit(world["c1"], mission.id)
    m.review(world["p1"], mission.id, approve=False)
    assert m.inventory(world["c1"].id) == frozenset()
    m.submit(world["c1"], mission.id)
    m.review(world["p1"], mission.id, approve=True)
    assert "garden_bed" in m.inventory(world["c1"].id)


def test_mission_title_rejects_contact_data(world):
    with pytest.raises(ValidationFailed):
        world["missions"].create(world["p1"], world["c1"].id, "Écris à moi@mail.com", "sofa_blue")


def test_cancel_blocks_submission(world):
    m = world["missions"]
    mission = m.create(world["p1"], world["c1"].id, "Mission annulée", "sofa_blue")
    m.cancel(world["p1"], mission.id)
    with pytest.raises(InvalidState):
        m.submit(world["c1"], mission.id)


# ---------- amitiés ----------
def test_friendship_needs_both_parents(world):
    code = world["store"].children[world["c2"].id].friend_code
    friendship = world["social"].request_friendship(world["c1"], code)
    world["social"].approve_friendship(world["p1"], friendship.id)
    assert friendship.status == "pending"
    assert not world["social"].are_friends(world["c1"].id, world["c2"].id)
    world["social"].approve_friendship(world["p2"], friendship.id)
    assert world["social"].are_friends(world["c1"].id, world["c2"].id)


def test_friendship_errors(world):
    s = world["social"]
    with pytest.raises(NotFound):
        s.request_friendship(world["c1"], "ZZZZZZZZ")
    own_code = world["store"].children[world["c1"].id].friend_code
    with pytest.raises(InvalidState):
        s.request_friendship(world["c1"], own_code)
    with pytest.raises(PermissionDenied):
        s.request_friendship(world["p1"], world["store"].children[world["c2"].id].friend_code)
    friendship = make_friends(world)
    with pytest.raises(PermissionDenied):
        s.approve_friendship(world["c1"], friendship.id)
    with pytest.raises(InvalidState):
        s.request_friendship(world["c1"], world["store"].children[world["c2"].id].friend_code)


# ---------- visites ----------
def test_visit_requires_friendship_and_open_policy(world):
    s = world["social"]
    with pytest.raises(PermissionDenied):
        s.request_visit(world["c1"], world["c2"].id)
    make_friends(world)
    world["accounts"].set_visit_policy(world["p2"], world["c2"].id, "closed")
    with pytest.raises(PermissionDenied):
        s.request_visit(world["c1"], world["c2"].id)


def test_visit_with_approval_flow_and_end(world):
    s = world["social"]
    make_friends(world)
    visit = s.request_visit(world["c1"], world["c2"].id)
    assert visit.status == "requested"
    with pytest.raises(PermissionDenied):
        s.respond_visit(world["c1"], visit.id, True)  # l'invité ne s'accepte pas lui-même
    s.respond_visit(world["c2"], visit.id, True)
    assert s.has_active_visit(world["c1"].id, world["c2"].id)
    with pytest.raises(PermissionDenied):
        s.end_visit(Principal("parent", "inconnu"), visit.id)
    s.end_visit(world["p2"], visit.id)
    assert not s.has_active_visit(world["c1"].id, world["c2"].id)


def test_visit_denied_and_open_policy_auto_accepts(world):
    s = world["social"]
    make_friends(world)
    visit = s.request_visit(world["c1"], world["c2"].id)
    s.respond_visit(world["p2"], visit.id, False)
    assert visit.status == "denied"
    world["accounts"].set_visit_policy(world["p2"], world["c2"].id, "friends_open")
    assert s.request_visit(world["c1"], world["c2"].id).status == "active"


def test_visit_expires_with_clock(world):
    s = world["social"]
    make_friends(world)
    visit = s.request_visit(world["c1"], world["c2"].id)
    world["clock"].t += social.VISIT_REQUEST_TTL + 1
    assert s.visit_status(visit.id) == "expired"
    world["accounts"].set_visit_policy(world["p2"], world["c2"].id, "friends_open")
    active = s.request_visit(world["c1"], world["c2"].id)
    world["clock"].t += social.VISIT_MAX_DURATION + 1
    assert s.visit_status(active.id) == "expired"


def test_block_revokes_friendship_and_ends_visits(world):
    s = world["social"]
    make_friends(world)
    world["accounts"].set_visit_policy(world["p2"], world["c2"].id, "friends_open")
    visit = s.request_visit(world["c1"], world["c2"].id)
    s.block(world["p2"], world["c2"].id, world["c1"].id)
    assert visit.status == "ended"
    assert not s.are_friends(world["c1"].id, world["c2"].id)
    with pytest.raises(PermissionDenied):
        s.request_friendship(world["c1"], world["store"].children[world["c2"].id].friend_code)
    with pytest.raises(PermissionDenied):
        s.block(world["p1"], world["c2"].id, world["c1"].id)  # pas son enfant


def test_house_capacity(world):
    s, acc = world["social"], world["accounts"]
    acc.set_visit_policy(world["p2"], world["c2"].id, "friends_open")
    guests = []
    for i in range(social.MAX_GUESTS + 1):
        parent = acc.register_parent(f"Parent invite {i}")
        child = acc.create_child(parent, f"Invite{i}")
        friendship = s.request_friendship(child, world["store"].children[world["c2"].id].friend_code)
        s.approve_friendship(parent, friendship.id)
        s.approve_friendship(world["p2"], friendship.id)
        guests.append(child)
    for guest in guests[:-1]:
        assert s.request_visit(guest, world["c2"].id).status == "active"
    with pytest.raises(InvalidState):
        s.request_visit(guests[-1], world["c2"].id)


# ---------- interactions prédéfinies (CP-05) ----------
def test_interaction_only_between_friends_and_only_catalog(world):
    i = world["inter"]
    with pytest.raises(PermissionDenied):
        i.send(world["c1"], world["c2"].id, "wave")
    make_friends(world)
    message = i.send(world["c1"], world["c2"].id, "hello")
    assert message["kind"] == "phrase"
    for free_text in ["salut ça va ?", "<script>", "", "WAVE", None, 42]:
        with pytest.raises(ValidationFailed):
            i.send(world["c1"], world["c2"].id, free_text)
    assert [m["interaction"] for m in i.read_inbox(world["c2"])] == ["hello"]
    assert i.read_inbox(world["c2"]) == []


def test_interaction_rate_limit(world):
    make_friends(world)
    for _ in range(interactions.RATE_LIMIT_COUNT):
        world["inter"].send(world["c1"], world["c2"].id, "wave")
    with pytest.raises(RateLimited):
        world["inter"].send(world["c1"], world["c2"].id, "wave")
    world["clock"].t += interactions.RATE_LIMIT_WINDOW + 1
    world["inter"].send(world["c1"], world["c2"].id, "wave")


def test_no_free_text_parameter_in_public_social_api():
    """CP-05 : aucune méthode publique d'interaction n'accepte de texte libre."""
    forbidden = {"text", "message", "body", "content", "comment", "chat"}
    for cls in (interactions.InteractionService, social.SocialService):
        for name, fn in inspect.getmembers(cls, inspect.isfunction):
            if name.startswith("_"):
                continue
            assert not forbidden & set(inspect.signature(fn).parameters), (cls.__name__, name)
