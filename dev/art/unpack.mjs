import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dequantize} from '@gltf-transform/functions';import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';import path from 'path';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const L='/tmp/npm1/_netforge_asset-library-files/package/library/lowpoly/';
for(const f of fs.readdirSync(L)){ if(/building|blaster|kart|sedan|truck|car|suv|van|speeder|tank|blocky|skyscraper|taxi|rover/.test(f))continue; const d=await io.read(L+f);await d.transform(dequantize());for(const e of d.getRoot().listExtensionsUsed())if(/meshopt|quantiz/i.test(e.extensionName))e.dispose();await io.write('glb/'+f,d);}
