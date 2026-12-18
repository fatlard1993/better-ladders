package justfatlard.better_ladders.gametest;

import justfatlard.better_ladders.Main;
import justfatlard.pandorical.api.PandoricalApi;
import justfatlard.pandorical.gametest.Pictures;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.phys.Vec3;

/**
 * The picture for the readme and the mod page: a rope ladder hanging down a stone face, and beside
 * it a wooden ladder standing in open air with nothing behind it, its rails and rungs standing
 * off one another.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;
	private static final int HIGH = 9;

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			connection.waitForChunksRender();
			// The ladder's depth and the rope ladder's look both come from Pandorical's client.
			server.waitFor(s -> PandoricalApi.isAvailable(connection.getServerPlayer()));
			Pictures.stage(context, server, Pictures.MORNING);

			BlockPos at = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				return Pictures.dryGround(s.overworld(), spawn.getX(), spawn.getZ(), 24);
			});
			if (at == null) throw new AssertionError("no dry ground near spawn");
			server.runOnServer(s -> {
				ServerLevel level = s.overworld();
				Pictures.clearAround(level, at, 14, HIGH + 4);
				// Level grass in front, the camera's side.
				for (BlockPos pos : BlockPos.betweenClosed(at.offset(-8, -1, -12), at.offset(8, -1, 0))) {
					level.setBlock(pos.below(), Blocks.DIRT.defaultBlockState(), 3);
					level.setBlock(pos, Blocks.GRASS_BLOCK.defaultBlockState(), 3);
					for (int up = 1; up <= HIGH + 3; up++) level.setBlock(pos.above(up), Blocks.AIR.defaultBlockState(), 3);
				}
				// A stone bank to the north, grass on top: the drop the rope goes down.
				for (BlockPos pos : BlockPos.betweenClosed(at.offset(-8, 0, 1), at.offset(8, HIGH, 7))) {
					level.setBlock(pos, Blocks.STONE.defaultBlockState(), 3);
				}
				for (BlockPos pos : BlockPos.betweenClosed(at.offset(-8, HIGH + 1, 1), at.offset(8, HIGH + 1, 7))) {
					level.setBlock(pos, Blocks.GRASS_BLOCK.defaultBlockState(), 3);
				}
				// The rope down the face, top to bottom.
				for (int up = 0; up <= HIGH; up++) {
					level.setBlock(at.offset(2, up, 0), Main.ROPE_LADDER.defaultBlockState()
						.setValue(LadderBlock.FACING, Direction.NORTH), 2 | 16);
				}
				// A wooden ladder standing on the grass with nothing at all behind it.
				for (int up = 0; up <= 4; up++) {
					level.setBlock(at.offset(-1, up, -4), Blocks.LADDER.defaultBlockState()
						.setValue(LadderBlock.FACING, Direction.EAST), 2 | 16);
				}
			});
			Pictures.look(server, Vec3.atBottomCenterOf(at).add(7.0, 1.6, -6.5), Vec3.atBottomCenterOf(at).add(0.3, 3.0, -2.0));
			Pictures.shoot(context, connection, "ladders");
		}
	}
}
