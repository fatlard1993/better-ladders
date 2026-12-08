package justfatlard.better_ladders.gametest;

import justfatlard.better_ladders.Main;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/** The rope ladder sits in Functional Blocks straight after vanilla's ladder, in no tab of its own. */
public final class CreativeTabPlacing implements FabricClientGameTest {
	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, Main.MOD_ID, session -> CreativePlacing.check(session, Main.MOD_ID)
			.after(CreativeModeTabs.FUNCTIONAL_BLOCKS, Items.LADDER, Main.ROPE_LADDER_ITEM)
			.verify());
		System.out.println("[better-ladders test] PASSED CreativeTabPlacing");
	}
}
