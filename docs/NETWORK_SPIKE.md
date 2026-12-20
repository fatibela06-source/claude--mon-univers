# Spike réseau minimal

Objectif : comparer une session de deux avatars et la reconnexion. Le serveur de test reste autoritaire.

| Moteur | Options à évaluer | Questions
|---|---|---|
| Unity | Netcode for GameObjects, Mirror, WebSocket client vers FastAPI | coût mobile, transports, reconnection, sécurité et licences
| Godot | High-Level Multiplayer (ENet/WebSocket), WebSocket vers FastAPI | transports mobiles, reconnection, interpolation, sécurité

## Message de référence V0
`{ "type":"avatar_state", "protocolVersion":1, "sessionId":"opaque", "sequence":42, "serverTimeMs":0, "position":[0,0,0], "yaw":0, "animation":"walk" }`

JSON pour le spike et la lisibilité; protobuf seulement si mesures montrent un besoin. Les positions reçues sont validées par le serveur. Interpolation côté client, snapshots horodatés, rejet des séquences anciennes. Les droits de maison et récompenses ne sont jamais déterminés par les messages clients.
