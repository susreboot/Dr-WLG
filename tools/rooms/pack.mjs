// Squeezes a room model with meshopt. Needs: npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer (GLTF_MODULES = folder that holds node_modules)
import { createRequire } from 'node:module';
const need = createRequire((process.env.GLTF_MODULES || process.cwd()) + '/x.js');
const { NodeIO } = need('@gltf-transform/core'), { ALL_EXTENSIONS, EXTMeshoptCompression } = need('@gltf-transform/extensions'), { reorder, quantize, prune } = need('@gltf-transform/functions'), { MeshoptEncoder } = need('meshoptimizer');
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }), doc = await io.read(process.argv[2]), names = () => doc.getRoot().listMeshes().map(m => m.getName() + ': ' + m.listPrimitives()[0].listSemantics().join(' ')).join('\n');
// cleanup stays off: the materials carry no textures here, so a clean-up would throw the texture coordinates away
await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size', cleanup: false }), quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeColor: 8, cleanup: false }), prune({ keepAttributes: true, keepLeaves: true }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
await io.write(process.argv[3], doc); console.log(names());
