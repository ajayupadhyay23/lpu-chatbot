/**
 * static/three_scene.js
 * =====================
 * Three.js Interactive 3D Background Canvas.
 * 
 * Features:
 * 1. Animated Particle Starfield (Orange & Cyan cyber glow)
 * 2. Floating 3D Graduation Cap / Futuristic Academic Monolith
 * 3. Soft Point Lights with dynamic oscillation
 * 4. Mouse-driven Parallax Camera reactivity
 * 5. 60 FPS optimization with VisibilityChange pausing & responsive particle counts
 */

(function () {
  'use strict';

  // Check if Three.js is loaded
  if (typeof THREE === 'undefined') {
    console.warn('Three.js CDN not available; skipping 3D background initialization.');
    return;
  }

  const canvas = document.getElementById('three-canvas');
  if (!canvas) return;

  // Scene, Camera, Renderer
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x090d16, 0.0018);

  const camera = new THREE.PerspectiveCamera(
    60,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
  );
  camera.position.z = 80;

  const renderer = new THREE.WebGLRenderer({
    canvas: canvas,
    alpha: true,
    antialias: true,
    powerPreference: 'high-performance'
  });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  // Lighting
  const ambientLight = new THREE.AmbientLight(0x1e1b4b, 1.2);
  scene.add(ambientLight);

  const orangeLight = new THREE.PointLight(0xff7700, 3.5, 150);
  orangeLight.position.set(30, 25, 40);
  scene.add(orangeLight);

  const blueLight = new THREE.PointLight(0x38bdf8, 2.5, 150);
  blueLight.position.set(-30, -25, 40);
  scene.add(blueLight);

  // 1. Particle Starfield
  const isMobile = window.innerWidth < 768;
  const particleCount = isMobile ? 400 : 1200;
  const geometry = new THREE.BufferGeometry();
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);

  const colorOrange = new THREE.Color(0xff7700);
  const colorCyan = new THREE.Color(0x38bdf8);

  for (let i = 0; i < particleCount; i++) {
    const idx = i * 3;
    positions[idx] = (Math.random() - 0.5) * 220;
    positions[idx + 1] = (Math.random() - 0.5) * 220;
    positions[idx + 2] = (Math.random() - 0.5) * 220;

    const mixedColor = Math.random() > 0.4 ? colorOrange : colorCyan;
    colors[idx] = mixedColor.r;
    colors[idx + 1] = mixedColor.g;
    colors[idx + 2] = mixedColor.b;
  }

  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

  const particleMaterial = new THREE.PointsMaterial({
    size: isMobile ? 1.4 : 1.8,
    vertexColors: true,
    transparent: true,
    opacity: 0.75,
    blending: THREE.AdditiveBlending
  });

  const starfield = new THREE.Points(geometry, particleMaterial);
  scene.add(starfield);

  // 2. 3D Floating Graduation Cap Object
  const capGroup = new THREE.Group();

  // Mortarboard top (Diamond flat box)
  const boardGeo = new THREE.BoxGeometry(16, 0.8, 16);
  const darkMat = new THREE.MeshStandardMaterial({
    color: 0x111827,
    roughness: 0.3,
    metalness: 0.8,
    wireframe: false
  });
  const mortarBoard = new THREE.Mesh(boardGeo, darkMat);
  mortarBoard.rotation.y = Math.PI / 4;
  capGroup.add(mortarBoard);

  // Skull cap base (Cylinder)
  const skullGeo = new THREE.CylinderGeometry(5, 5, 4, 16);
  const skullMat = new THREE.MeshStandardMaterial({
    color: 0x1f2937,
    roughness: 0.5
  });
  const skullCap = new THREE.Mesh(skullGeo, skullMat);
  skullCap.position.y = -2.2;
  capGroup.add(skullCap);

  // Golden Button on top
  const buttonGeo = new THREE.SphereGeometry(0.8, 16, 16);
  const goldMat = new THREE.MeshStandardMaterial({
    color: 0xffaa00,
    metalness: 0.9,
    roughness: 0.2,
    emissive: 0xff7700,
    emissiveIntensity: 0.3
  });
  const button = new THREE.Mesh(buttonGeo, goldMat);
  button.position.y = 0.8;
  capGroup.add(button);

  // Glowing Orange Outer Ring
  const ringGeo = new THREE.TorusGeometry(14, 0.2, 16, 64);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0xff7700,
    transparent: true,
    opacity: 0.5
  });
  const haloRing = new THREE.Mesh(ringGeo, ringMat);
  haloRing.rotation.x = Math.PI / 2;
  capGroup.add(haloRing);

  capGroup.position.set(32, -10, 10);
  scene.add(capGroup);

  // Mouse Parallax coordinates
  let mouseX = 0;
  let mouseY = 0;
  let targetX = 0;
  let targetY = 0;

  window.addEventListener('mousemove', (e) => {
    mouseX = (e.clientX - window.innerWidth / 2) * 0.05;
    mouseY = (e.clientY - window.innerHeight / 2) * 0.05;
  });

  // Window resize handler
  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // Tab Visibility optimization (Pause 60fps render loop when tab inactive)
  let isPageVisible = true;
  document.addEventListener('visibilitychange', () => {
    isPageVisible = !document.hidden;
  });

  // Animation Loop
  let clock = new THREE.Clock();

  function animate() {
    requestAnimationFrame(animate);

    if (!isPageVisible) return;

    const elapsedTime = clock.getElapsedTime();

    // Smooth camera parallax
    targetX += (mouseX - targetX) * 0.04;
    targetY += (mouseY - targetY) * 0.04;
    camera.position.x = targetX * 0.3;
    camera.position.y = -targetY * 0.3;
    camera.lookAt(scene.position);

    // Rotate starfield slowly
    starfield.rotation.y = elapsedTime * 0.02;
    starfield.rotation.x = elapsedTime * 0.01;

    // Animate 3D Graduation Cap
    capGroup.rotation.y = elapsedTime * 0.4;
    capGroup.position.y = -10 + Math.sin(elapsedTime * 1.5) * 2.5;
    haloRing.rotation.z = elapsedTime * 0.6;

    // Subtle light pulsing
    orangeLight.intensity = 3.0 + Math.sin(elapsedTime * 2.0) * 0.8;
    blueLight.intensity = 2.0 + Math.cos(elapsedTime * 1.8) * 0.6;

    renderer.render(scene, camera);
  }

  animate();
})();
