# Ladders

## Ladders are not flat

Vanilla's ladder is one plane with a ladder drawn on it, which is why a ladder seen edge-on is not there at all. This is the same picture given depth: two rails standing a pixel off the wall, four rungs between them.

**It is vanilla's own texture, rearranged.** Each face takes the part of `block/ladder.png` that already shows that part (rails from the texture's rail columns, rungs from its rung rows), so a resource pack that retextures ladders still retextures these.

## Ladders hold themselves up

Vanilla wants a solid face behind every rung, which turns a climb down a shaft into a building job: you build a wall you did not want, to hang a ladder on, in a hole you are about to leave.

Here a ladder stays where you put it. Placed in open air it takes the direction you were facing; placed on a wall it still takes the wall's, because a ladder that has a wall should agree with it. And a ladder whose wall is later mined stays hanging rather than popping off.
