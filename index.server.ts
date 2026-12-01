import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { PluginServerContext } from "@getpaseo/plugin/server";
import { registerPaseoUsage } from "./server/paseo-usage";
export default function contribute(server: PluginServerContext) {
 const read = async () => JSON.parse(await readFile(join(process.env.PASEO_HOME!, "fixture-state.json"), "utf8"));
 registerPaseoUsage(server, { ready: Promise.resolve(), store: { read }, usage: { list: async () => (await read()).snapshots } });
 return () => {};
}
