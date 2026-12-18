# Better Ladders

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/better-ladders"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Ladders with real rails and rungs that stand up wherever you put them, and a rope ladder you throw off a ledge to unroll itself down the drop.

![A rope ladder with white rope rails and wooden slats hanging down a stone face, and beside it a wooden ladder standing upright on open grass with nothing behind it](screenshots/ladders.jpg)

## What to know

- **Ladders are not flat**: two rails standing a pixel off the wall, four rungs between them, made from vanilla's own texture, so a resource pack that retextures ladders still retextures these.
- **Ladders hold themselves up.** Placed in open air a ladder takes the direction you were facing, and a ladder whose wall is later mined stays hanging.
- **Rope Ladder**: six string down the sides and a stick in the middle make two. Throw it at a wall or off a ledge and it unrolls downward until it reaches the ground or you run out.
- **Cut it anywhere and everything under it comes down**, or sneak and use the top rung to haul the whole rope up into your inventory. Nothing is lost doing it.

## Learn more

- [Ladders](docs/ladders.md): how the ladder is given depth, and why it stays where you put it.
- [Rope Ladder](docs/rope-ladder.md): the recipe, how it unrolls off a wall, a ledge or another rope, and cutting it and hauling it up.

## For server owners

### Pandorical

Better Ladders runs server-side, and needs [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) there: the server will not load this mod without them. It ships the 3D ladder model and the rope ladder's own block, item and model through Pandorical's content sync.

**The Pandorical mod must be installed client-side.** The rope ladder is a real registered block and item, new to the game, so a game without Pandorical cannot join a server running this mod.

### Development

Installing, the map of the source and the art pipeline are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
