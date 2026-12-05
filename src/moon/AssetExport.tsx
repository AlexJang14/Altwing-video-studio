import {useEffect, useState} from 'react';
import {useThree} from '@react-three/fiber';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {delayRender, continueRender, cancelRender} from 'remotion';

/** Local-only export of the actual rendered Moon asset, not a substitute model. */
export function MoonAssetExport({name}: {name: string}) {
  const {scene} = useThree(), [handle] = useState(() => delayRender('Export actual Moon geometry'));
  useEffect(() => {
    let alive = true, timer: ReturnType<typeof setTimeout>;
    const exportWhenReady = async () => {
      const object = scene.getObjectByName('MoonMechanicalEnvironment');
      if (!object) {timer = setTimeout(exportWhenReady, 200);return;}
      try {
        object.updateMatrixWorld(true);
        const data = await new GLTFExporter().parseAsync(object, {binary: true, maxTextureSize: 2048, onlyVisible: true});
        if (!(data instanceof ArrayBuffer)) throw Error('Moon asset is not a binary glTF');
        const response = await fetch('http://127.0.0.1:8126/' + encodeURIComponent(name), {method: 'POST', body: data});
        if (!response.ok) throw Error('Local Moon export failed: ' + response.status);
        if (alive) continueRender(handle);
      } catch (e) {cancelRender(e instanceof Error ? e : new Error(String(e)));}
    };
    timer = setTimeout(exportWhenReady, 800);
    return () => {alive = false;clearTimeout(timer);};
  }, [scene, handle, name]);
  return null;
}
