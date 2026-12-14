// three.js r158, trimmed to what the home page needs: the hero poses (glTF + meshopt) and the floating equipment.
// Build: npx esbuild tools/three-gym-entry.js --bundle --minify --format=iife --global-name=THREE --outfile=site/vendor/three.gym.min.js
export {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, Color, Fog, Vector2, Vector3, Euler, Quaternion, Clock, Raycaster, MathUtils,
  MeshStandardMaterial, MeshPhysicalMaterial, CylinderGeometry, LatheGeometry, TorusGeometry, TubeGeometry, BoxGeometry, SphereGeometry,
  CatmullRomCurve3, DirectionalLight, HemisphereLight, PointLight, AmbientLight, PMREMGenerator, SRGBColorSpace, ACESFilmicToneMapping,
  Box3, CanvasTexture, RepeatWrapping, DoubleSide, MeshBasicMaterial, PlaneGeometry, CircleGeometry, AdditiveBlending
} from 'three';
export { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
export { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
export { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
