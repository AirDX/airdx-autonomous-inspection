import * as THREE from 'three';

import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { FlyControls } from 'three/addons/controls/FlyControls.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';

const A320_frames = {"frames" : [
  3.5,
  3.85,
  4.09,
  4.33,
  4.546,
  4.762,
  4.967,
  5.194,
  5.394,
   5.594,
   5.794,
   6.053,
   6.311,
   6.570,
   6.828,
   7.087,
   7.318,
   7.599,
   7.830,
   8.077,
   8.433,
   8.966,
   9.500,
   9.766,
   10.033,
   10.566]
}

let photos_poses = null;
let current_photo = 0;
let num_photos = null;

let photos = [];

// scene and camera
const	scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
//scene.background = new THREE.Color(0x055BA6);

const webgl_viz = document.getElementById("viz");

console.log(webgl_viz.width);
console.log(webgl_viz.height);

const camera = new THREE.PerspectiveCamera( 75, webgl_viz.width / webgl_viz.height, 0.1, 1000 ); 
camera.aspect = parseInt(window.getComputedStyle(webgl_viz).height) / parseInt(window.getComputedStyle(webgl_viz).width);

// renderer
const renderer = new THREE.WebGLRenderer( { canvas: document.getElementById("viz") });
renderer.setPixelRatio( 10 );
console.log(window.devicePixelRatio);
console.log(webgl_viz.height);

const loader = new OBJLoader();
const exr_loader = new EXRLoader();

// Add callback to button click
let obj_file = null;
let exr_file = null;
let submit_file_button = document.getElementById("file_upload");
submit_file_button.addEventListener("change", handleFiles, false);
function handleFiles() {
  console.log("Button clicked");
  let files = document.getElementById("file_upload").files;
  // See which file is a JSON file
  let poses_json = null;
  for (let i = 0; i < files.length; i++) {
    let file = files[i];
    //console.log(file.name);
    if (file.name.includes(".json")) {
      poses_json = file;
    }
    if (file.name.includes(".exr")) {
        exr_file=file;
      }
    if (file.name.includes(".obj")) {
      obj_file = file;
    }else{
      photos.push(file);
    }
  }
  
  console.log(poses_json);
  console.log(obj_file);
  console.log(photos);

  let reader = new FileReader();
  reader.onload = function(e) {
    photos_poses = JSON.parse(e.target.result);
    console.log(photos_poses);
    num_photos = photos_poses["cameras"].length;
    console.log(num_photos);

    for (let i = 0; i < num_photos; i++) {
      let photo_pose = photos_poses["cameras"][i].position;
      //console.log(photo_pose);
      let geometry = new THREE.SphereGeometry( 0.05, 1, 1 );
      let material = new THREE.MeshPhongMaterial( {color: 0x00dd00} );
      let sphere = new THREE.Mesh( geometry, material );
      sphere.position.set(photo_pose[0], photo_pose[2], photo_pose[1]);
      scene.add( sphere );
    }
  }
  reader.readAsText(poses_json);


  submit_file_button.style.display = "none";
  let viz_controls = document.getElementById("Inviz");
  viz_controls.style.display = "inline-block";

  loadEntities();
};


function loadEntities () {
 
  //World axis marker
  const worldAxis = new THREE.AxesHelper( 5 );
  scene.add( worldAxis );

  
//   loader.load('teddy.obj',
// 	function ( object ) {
//     scene.add( object );
//     console.log("Loaded mesh");
// 	  },
// 	  function ( xhr ) {
// 		  //console.log( ( xhr.loaded / xhr.total * 100 ) + '% loaded' );
// 	  },
// 	  function ( error ) {
//       console.log(error)
// 		  console.log( 'An error happened' );
// 	  }
//   );

  // Load from obj_file variable
  loader.load(URL.createObjectURL(obj_file),
  function ( geometry ) {
    let loading_placeholder = document.getElementById("loading_placeholder");
    loading_placeholder.style.display = "none";

    geometry.traverse( function ( child ) { 
      if ( child instanceof THREE.Mesh ) {
        exr_loader.load(URL.createObjectURL(exr_file), function ( texture ) {
          child.material = new THREE.MeshBasicMaterial( { map: texture } );
        });
      }      
    });
    geometry.position.set(0, 0, 0);
    scene.add( geometry );

    console.log("Loaded mesh");
	  },
	  function ( xhr ) {
		  console.log( ( xhr.loaded / xhr.total * 100 ) + '% loaded' );
	  },
	  function ( error ) {
      console.log(error)
		  console.log( 'An error happened' );
	  }
  );

  //console.log("DEBUGGGGG");
  //console.log(photos_poses);

  // Place photo poses
  /*for (let i = 1; i <= num_photos; i++) {
      let photo_pose = photos_poses["cameras"][i].position;
      console.log(photo_pose);
      let geometry = new THREE.SphereGeometry( 0.1, 32, 32 );
      let material = new THREE.MeshBasicMaterial( {color: 0xffff00} );
      let sphere = new THREE.Mesh( geometry, material );
      sphere.position.set(photo_pose["x"], photo_pose["y"], photo_pose["z"]);
      scene.add( sphere );
  }*/

  const geometry = new THREE.PlaneGeometry( 100, 100 );
  const material = new THREE.MeshBasicMaterial( {color: 0x4c4c4c, side: THREE.DoubleSide} );
  const plane = new THREE.Mesh( geometry, material );
  plane.applyQuaternion(new THREE.Quaternion(0.71, 0, 0, 0.71));
  scene.add( plane );

  // Place 5x5 planes along A320 frames
  let geometry2 = new THREE.PlaneGeometry( 5, 5 );
  let material2 = new THREE.MeshBasicMaterial( {color: 0xff0000, side: THREE.DoubleSide} );
 
  console.log("Num frames");
  console.log(A320_frames.frames.length);
  console.log(parseFloat(A320_frames.frames[0]));
  /*for (let i = 0; i < A320_frames.frames.length; i++){
    let geometry2 = new THREE.PlaneGeometry( 5, 5 );
    let material2 = new THREE.MeshBasicMaterial( {color: 0xff0000, side: THREE.DoubleSide, opacity: 0.1, transparent: true} );
    let plane2 = new THREE.Mesh( geometry2, material2 );
    plane2.position.set( 0, 3.7, -parseFloat(A320_frames.frames[i]) );
    plane2.applyQuaternion(new THREE.Quaternion(0, 0, 0.71, 0.71));
    scene.add(plane2);
    console.log("added plane");
  }*/
  /*const points = [];
  for (let i = 0; i < A320_frames.frames.length; i++){
    points.push( new THREE.Vector3( 0, 3.7, -parseFloat(A320_frames.frames[i])) );
  }*/

  for (let i = 0; i < A320_frames.frames.length; i++){
    let geom = new THREE.BoxGeometry(5, 5, A320_frames.frames[i]-A320_frames.frames[i+1] );
    let wir = new THREE.WireframeGeometry(geom);
    let mat = new THREE.LineBasicMaterial({color: 0xff0000, opacity: 0.5, transparent: true});
    let wireframe = new THREE.LineSegments(wir, mat);
    wireframe.position.set(0, 3.7, -A320_frames.frames[i]);
    wireframe.applyQuaternion(new THREE.Quaternion(0, 0, -0.71, 0.71));
    scene.add(wireframe);
  }

  /*console.log(points);
  const geometry3 = new THREE.BufferGeometry().setFromPoints( points );
  const line = new THREE.Line( geometry3, material );
  scene.add( line );
  */

}

const ambientLight = new THREE.AmbientLight( 0xffffff, 2);
scene.add( ambientLight );

//const pointLight = new THREE.PointLight( 0xffffff, 3 );
//camera.add( pointLight );
//scene.add( camera );

const directionalLight = new THREE.DirectionalLight( 0xffffff, 0.5 );
scene.add( directionalLight );
  
camera.position.z = 5;
camera.position.y = 1;
camera.position.x = 1;

let view_state = "orbit";
let controls = new OrbitControls( camera, renderer.domElement );

controls.minZoom = 0.5;
controls.maxZoom = 2;
controls.maxDistance = 5;
controls.minDistance = 2;

//button click functionality
let toggle_view_button = document.getElementById("toggle_view");
toggle_view_button.onclick = function() {
  if (view_state == "orbit") {
    view_state = "fly";
  }else if (view_state == "fly") {
    view_state = "orbit";
  }
  
  document.getElementById("current_view_mode").innerHTML = "Current controls: " + view_state.toString();

  controls.dispose();

  if (view_state == "orbit") {
    controls = new OrbitControls( camera, renderer.domElement );
    controls.minZoom = 0.5;
    controls.maxZoom = 2;
    controls.maxDistance = 5;
    controls.minDistance = 2;
  }else if (view_state == "fly") {
    controls = new FlyControls( camera, renderer.domElement );
    controls.movementSpeed = 1;
    controls.rollSpeed = 0.1;
    controls.autoForward = false;
    controls.dragToLook = true;
    controls.enabled = true;
  }
}

let next_photo_button = document.getElementById("next_photo");
next_photo_button.onclick = function() {
  let next_photo = parseInt(current_photo) + 1;
  if (next_photo > num_photos) {
    next_photo = 1;
  }

  let current_photo_label = document.getElementById("current_photo");
  current_photo_label.innerHTML = "Photo " + next_photo.toString();

  current_photo = next_photo;
  let photo_pose = photos_poses.cameras[current_photo].position;
  if (view_state == "orbit") {
    controls.target.set(photo_pose[0], photo_pose[2], photo_pose[1]);
  }else if (view_state == "fly") {
    camera.position.x = photo_pose[0];
    camera.position.y = photo_pose[2];
    camera.position.z = photo_pose[1];
    camera.rotation.set(0, 0, 0);
  }
}

let prev_photo_button = document.getElementById("prev_photo");
prev_photo_button.onclick = function() {
  let prev_photo = parseInt(current_photo) - 1;
  if (prev_photo < 1) {
    prev_photo = num_photos;
  }

  let current_photo_label = document.getElementById("current_photo");
  current_photo_label.innerHTML = "Photo " + prev_photo.toString();

  current_photo = prev_photo;
  let photo_pose = photos_poses.cameras[current_photo].position;
  if (view_state == "orbit") {
    controls.target.set(photo_pose[0], photo_pose[2], photo_pose[1]);
  }else if (view_state == "fly") {
    camera.position.x = photo_pose[0];
    camera.position.y = photo_pose[2];
    camera.position.z = photo_pose[1];
    camera.rotation.set(0, 0, 0);
  }
}

/*const controls = new FlyControls( camera, renderer.domElement );
controls.movementSpeed = 1;
controls.rollSpeed = 0.05;
controls.autoForward = false;
controls.dragToLook = true;
controls.enabled = true;*/

controls.addEventListener( 'change', render );

window.addEventListener( 'resize', onWindowResize );

function onWindowResize() {
  const webgl_viz = document.getElementById("viz");
  renderer.setPixelRatio( window.devicePixelRatio );
  camera.aspect = webgl_viz.clientWidth / webgl_viz.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize( webgl_viz.clientWidth, webgl_viz.clientHeight );
}

function render() {
  renderer.render( scene, camera );
}

function animate() {
  controls.update(0.05);
  requestAnimationFrame( animate );
  renderer.render( scene, camera );
}

animate();