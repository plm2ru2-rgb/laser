import type { IAssetsOptions, IInitializeOptions, PyjsModule } from "./types";
export * from "./types";
export { DEFAULT_CHANNELS, DEFAULT_CDN_URL, PACKAGE_NAME, PACKAGE_VERSION } from "./constants";
/**
 * Create and initialize a pyjs runtime (wasm32).
 *
 * ```js
 * const pyjs = await initializePyjsRuntime({ packages: ["numpy"] });
 * pyjs.runPython("import numpy");
 * ```
 */
export declare function initializePyjsRuntime(options?: IInitializeOptions): Promise<PyjsModule>;
/**
 * Compile the runtime wasm once, e.g. in the main thread, and post it to
 * workers: `initializePyjsRuntime({ wasmModule })` (no second compile).
 */
export declare function compileRuntime(options?: IAssetsOptions): Promise<WebAssembly.Module>;
export default initializePyjsRuntime;
