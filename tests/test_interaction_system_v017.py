import pytest
from core.interaction_system import Interactable, InteractionSystem

def obj(kind="sofa", capacity=1, enabled=True):
    return Interactable("chair-1",kind,(1.5,0,1.5),((1,0,1),(2,0,1)),capacity,enabled)

def test_reachable_approach_and_animation():
    p=InteractionSystem().plan(obj(),{(2,0,1)})
    assert (p.status,p.activity,p.approach_cell,p.animation)==("ready","sit",(2,0,1),"sit_down")

def test_blocked_has_no_animation():
    p=InteractionSystem().plan(obj(),{(8,0,8)})
    assert p.status=="blocked" and p.animation is None

def test_capacity_and_multi_seat():
    s=InteractionSystem()
    assert s.plan(obj(),{(1,0,1)},{"chair-1":["other"]}).status=="occupied"
    assert s.plan(obj(capacity=2),{(1,0,1)},{"chair-1":["other"]}).status=="ready"

def test_disabled_and_unsupported():
    s=InteractionSystem()
    assert s.plan(obj(enabled=False),{(1,0,1)}).status=="unavailable"
    assert s.plan(obj("lamp"),{(1,0,1)}).status=="unsupported"

def test_state_machine():
    s=InteractionSystem(); p=s.plan(obj(),{(1,0,1)})
    assert [s.next_state(x,p) for x in ("idle","approaching","interacting")]==["approaching","interacting","idle"]

def test_invalid_state():
    with pytest.raises(ValueError):
        InteractionSystem().next_state("teleport",InteractionSystem().plan(obj(),{(1,0,1)}))
