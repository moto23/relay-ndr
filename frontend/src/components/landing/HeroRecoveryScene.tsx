import { useEffect, useRef } from "react";
import * as THREE from "three";

interface HeroRecoverySceneProps {
  onError?: () => void;
  className?: string;
}

/**
 * Original lightweight Three.js stylized logistics diorama:
 * - Matte architectural routing deck with fine grid etching
 * - Ivory/sage delivery parcel with forest tape strap and mint routing seal
 * - Curved transportation recovery arc linking failed origin (coral) through
 *   confirmation waypoint (blue) to verified destination (mint)
 * - Single compositor-friendly signal capsule travelling smoothly along the curve
 *
 * Pauses offscreen and when tab is hidden; disposes all GPU resources cleanly.
 */
export function HeroRecoveryScene({
  onError,
  className = "",
}: HeroRecoverySceneProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance",
      });
    } catch {
      onError?.();
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(container.clientWidth || 560, container.clientHeight || 420);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();

    const width = container.clientWidth || 560;
    const height = container.clientHeight || 420;
    const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 60);
    camera.position.set(5.7, 4.7, 6.8);
    camera.lookAt(0, 0.55, 0);

    // Three-point studio lighting anchored to the forest/ivory/mint palette
    const ambient = new THREE.AmbientLight(0xdce9e3, 0.55);
    scene.add(ambient);

    const hemi = new THREE.HemisphereLight(0xf6f4ee, 0x102c2d, 0.65);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight(0xf6f4ee, 2.0);
    keyLight.position.set(5.5, 9.0, 5.5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    keyLight.shadow.camera.near = 1;
    keyLight.shadow.camera.far = 25;
    keyLight.shadow.camera.left = -6;
    keyLight.shadow.camera.right = 6;
    keyLight.shadow.camera.top = 6;
    keyLight.shadow.camera.bottom = -6;
    keyLight.shadow.bias = -0.0006;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0xa5d4c2, 0.9);
    rimLight.position.set(-6.0, 4.0, -5.0);
    scene.add(rimLight);

    // Root diorama group for restrained ambient breathing and subtle pointer parallax
    const root = new THREE.Group();
    scene.add(root);

    const disposables: { dispose: () => void }[] = [];
    const track = <T extends { dispose: () => void }>(item: T): T => {
      disposables.push(item);
      return item;
    };

    // Architectural routing deck
    const deckGeo = track(new THREE.BoxGeometry(6.8, 0.28, 4.6));
    const deckMat = track(
      new THREE.MeshStandardMaterial({
        color: 0x183938,
        roughness: 0.78,
        metalness: 0.12,
      }),
    );
    const deck = new THREE.Mesh(deckGeo, deckMat);
    deck.position.y = -0.14;
    deck.receiveShadow = true;
    root.add(deck);

    // Hairline deck rim highlight
    const rimEdgeGeo = track(new THREE.EdgesGeometry(deckGeo));
    const rimEdgeMat = track(
      new THREE.LineBasicMaterial({
        color: 0xa5d4c2,
        transparent: true,
        opacity: 0.24,
      }),
    );
    const deckEdges = new THREE.LineSegments(rimEdgeGeo, rimEdgeMat);
    deckEdges.position.copy(deck.position);
    root.add(deckEdges);

    // Subtle grid etching across deck surface
    const gridPts: THREE.Vector3[] = [];
    for (let x = -3.0; x <= 3.01; x += 0.6) {
      gridPts.push(new THREE.Vector3(x, 0.006, -2.0));
      gridPts.push(new THREE.Vector3(x, 0.006, 2.0));
    }
    for (let z = -2.0; z <= 2.01; z += 0.5) {
      gridPts.push(new THREE.Vector3(-3.0, 0.006, z));
      gridPts.push(new THREE.Vector3(3.0, 0.006, z));
    }
    const gridGeo = track(new THREE.BufferGeometry().setFromPoints(gridPts));
    const gridMat = track(
      new THREE.LineBasicMaterial({
        color: 0xa5d4c2,
        transparent: true,
        opacity: 0.1,
      }),
    );
    root.add(new THREE.LineSegments(gridGeo, gridMat));

    // Stylized delivery parcel assembly centered slightly forward
    const parcelGroup = new THREE.Group();
    parcelGroup.position.set(0, 0.72, 0.2);
    parcelGroup.rotation.y = 0.28;
    root.add(parcelGroup);

    const boxGeo = track(new THREE.BoxGeometry(1.52, 1.44, 1.52));
    const boxMat = track(
      new THREE.MeshStandardMaterial({
        color: 0xe6e8df,
        roughness: 0.62,
        metalness: 0.05,
      }),
    );
    const parcel = new THREE.Mesh(boxGeo, boxMat);
    parcel.castShadow = true;
    parcel.receiveShadow = true;
    parcelGroup.add(parcel);

    // Subtle architectural green tape band across top and sides
    const tapeTopGeo = track(new THREE.BoxGeometry(1.54, 0.04, 0.34));
    const tapeMat = track(
      new THREE.MeshStandardMaterial({
        color: 0x214745,
        roughness: 0.45,
        metalness: 0.15,
      }),
    );
    const tapeTop = new THREE.Mesh(tapeTopGeo, tapeMat);
    tapeTop.position.y = 0.72;
    parcelGroup.add(tapeTop);

    const tapeSideGeo = track(new THREE.BoxGeometry(1.56, 0.42, 0.34));
    const tapeSide = new THREE.Mesh(tapeSideGeo, tapeMat);
    tapeSide.position.y = 0.52;
    parcelGroup.add(tapeSide);

    // Mint routing label seal on front face
    const sealGeo = track(new THREE.BoxGeometry(0.56, 0.34, 0.03));
    const sealMat = track(
      new THREE.MeshStandardMaterial({
        color: 0xa5d4c2,
        roughness: 0.35,
        metalness: 0.1,
      }),
    );
    const seal = new THREE.Mesh(sealGeo, sealMat);
    seal.position.set(-0.28, 0.18, 0.77);
    parcelGroup.add(seal);

    // Dark barcode/routing bars on the seal
    const barGeo = track(new THREE.BoxGeometry(0.36, 0.035, 0.035));
    const barMat = track(
      new THREE.MeshStandardMaterial({ color: 0x102c2d, roughness: 0.8 }),
    );
    const bar1 = new THREE.Mesh(barGeo, barMat);
    bar1.position.set(-0.28, 0.22, 0.775);
    parcelGroup.add(bar1);
    const bar2 = new THREE.Mesh(barGeo, barMat);
    bar2.scale.x = 0.65;
    bar2.position.set(-0.34, 0.13, 0.775);
    parcelGroup.add(bar2);

    // Waypoint pads: Failed origin (coral), confirmation mid-node (blue), verified destination (mint)
    const originPos = new THREE.Vector3(-2.35, 0.08, 0.82);
    const midPos = new THREE.Vector3(0.0, 2.38, -0.35);
    const destPos = new THREE.Vector3(2.38, 0.08, -0.68);

    function createDockPad(pos: THREE.Vector3, colorHex: number, radius: number) {
      const padGroup = new THREE.Group();
      padGroup.position.set(pos.x, 0.02, pos.z);

      const baseGeo = track(new THREE.CylinderGeometry(radius, radius * 1.06, 0.09, 36));
      const baseMat = track(
        new THREE.MeshStandardMaterial({
          color: colorHex,
          roughness: 0.38,
          metalness: 0.25,
          transparent: true,
          opacity: 0.24,
        }),
      );
      const base = new THREE.Mesh(baseGeo, baseMat);
      padGroup.add(base);

      const ringGeo = track(new THREE.TorusGeometry(radius, 0.022, 12, 48));
      const ringMat = track(
        new THREE.MeshBasicMaterial({
          color: colorHex,
          transparent: true,
          opacity: 0.78,
        }),
      );
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.rotation.x = Math.PI / 2;
      ring.position.y = 0.05;
      padGroup.add(ring);

      const coreGeo = track(new THREE.SphereGeometry(0.14, 24, 24));
      const coreMat = track(
        new THREE.MeshStandardMaterial({
          color: colorHex,
          emissive: colorHex,
          emissiveIntensity: 0.55,
          roughness: 0.25,
        }),
      );
      const core = new THREE.Mesh(coreGeo, coreMat);
      core.position.y = 0.14;
      core.castShadow = true;
      padGroup.add(core);

      root.add(padGroup);
      return core;
    }

    createDockPad(originPos, 0xe88c86, 0.42);
    const destCore = createDockPad(destPos, 0xa5d4c2, 0.5);

    // Mid-air confirmation waypoint marker above the parcel
    const midGeo = track(new THREE.SphereGeometry(0.125, 24, 24));
    const midMat = track(
      new THREE.MeshStandardMaterial({
        color: 0x8eb9f3,
        emissive: 0x8eb9f3,
        emissiveIntensity: 0.5,
        roughness: 0.25,
      }),
    );
    const midNode = new THREE.Mesh(midGeo, midMat);
    midNode.position.copy(midPos);
    root.add(midNode);

    // Curved transportation recovery arc linking origin -> confirmation -> verified destination
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(originPos.x, 0.16, originPos.z),
      new THREE.Vector3(-1.35, 1.72, 0.3),
      midPos,
      new THREE.Vector3(1.42, 1.65, -0.58),
      new THREE.Vector3(destPos.x, 0.16, destPos.z),
    ]);

    const tubeGeo = track(new THREE.TubeGeometry(curve, 80, 0.042, 12, false));
    // Vertex color gradient from coral (failure) -> blue (AI/confirm) -> mint (verified)
    const cFail = new THREE.Color(0xe88c86);
    const cMid = new THREE.Color(0x8eb9f3);
    const cOk = new THREE.Color(0xa5d4c2);
    const posAttr = tubeGeo.attributes.position;
    const uvAttr = tubeGeo.attributes.uv;
    if (posAttr && uvAttr) {
      const count = posAttr.count;
      const colors = new Float32Array(count * 3);
      const tmp = new THREE.Color();
      for (let i = 0; i < count; i += 1) {
        const u = uvAttr.getX(i);
        if (u < 0.48) {
          tmp.copy(cFail).lerp(cMid, u / 0.48);
        } else {
          tmp.copy(cMid).lerp(cOk, (u - 0.48) / 0.52);
        }
        colors[i * 3] = tmp.r;
        colors[i * 3 + 1] = tmp.g;
        colors[i * 3 + 2] = tmp.b;
      }
      tubeGeo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    }

    const tubeMat = track(
      new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: 0.92,
      }),
    );
    const arcTube = new THREE.Mesh(tubeGeo, tubeMat);
    root.add(arcTube);

    // Subtle interrupted ground path (failed original route)
    const dashedPts = [
      new THREE.Vector3(originPos.x, 0.025, originPos.z),
      new THREE.Vector3(-0.3, 0.025, 1.38),
      new THREE.Vector3(destPos.x, 0.025, destPos.z),
    ];
    const dashedCurve = new THREE.CatmullRomCurve3(dashedPts);
    const dashedGeo = track(
      new THREE.BufferGeometry().setFromPoints(dashedCurve.getPoints(36)),
    );
    const dashedMat = track(
      new THREE.LineDashedMaterial({
        color: 0xe88c86,
        dashSize: 0.16,
        gapSize: 0.14,
        transparent: true,
        opacity: 0.34,
      }),
    );
    const dashedLine = new THREE.Line(dashedGeo, dashedMat);
    dashedLine.computeLineDistances();
    root.add(dashedLine);

    // Traveling recovery signal capsule along the curve
    const beaconGeo = track(new THREE.SphereGeometry(0.11, 20, 20));
    const beaconMat = track(
      new THREE.MeshBasicMaterial({
        color: 0xf6f4ee,
      }),
    );
    const beacon = new THREE.Mesh(beaconGeo, beaconMat);
    root.add(beacon);

    const haloGeo = track(new THREE.SphereGeometry(0.2, 16, 16));
    const haloMat = track(
      new THREE.MeshBasicMaterial({
        color: 0xa5d4c2,
        transparent: true,
        opacity: 0.28,
      }),
    );
    const halo = new THREE.Mesh(haloGeo, haloMat);
    beacon.add(halo);

    // Bounded pointer parallax (gentle, never hijacks scrolling)
    let targetRotY = -0.06;
    let targetRotX = 0;
    const onPointerMove = (e: PointerEvent) => {
      const rect = container.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const nx = (e.clientX - rect.left) / rect.width - 0.5;
      const ny = (e.clientY - rect.top) / rect.height - 0.5;
      targetRotY = -0.06 + nx * 0.14;
      targetRotX = ny * 0.06;
    };
    const onPointerLeave = () => {
      targetRotY = -0.06;
      targetRotX = 0;
    };
    container.addEventListener("pointermove", onPointerMove);
    container.addEventListener("pointerleave", onPointerLeave);

    const handleContextLost = (event: Event) => {
      event.preventDefault();
      onError?.();
    };
    renderer.domElement.addEventListener("webglcontextlost", handleContextLost);

    const resizeObserver = new ResizeObserver((entries) => {
      const entry = entries[0];
      if (!entry) return;
      const w = Math.max(1, entry.contentRect.width);
      const h = Math.max(1, entry.contentRect.height);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    });
    resizeObserver.observe(container);

    let isVisible = true;
    let pageVisible = !document.hidden;
    const intersectionObserver = new IntersectionObserver(
      (entries) => {
        isVisible = entries.some((entry) => entry.isIntersecting);
      },
      { threshold: 0.05 },
    );
    intersectionObserver.observe(container);

    const onVisibilityChange = () => {
      pageVisible = !document.hidden;
    };
    document.addEventListener("visibilitychange", onVisibilityChange);

    let rafId = 0;
    const clock = new THREE.Clock();
    const posTmp = new THREE.Vector3();
    const colorTmp = new THREE.Color();

    const animate = () => {
      rafId = window.requestAnimationFrame(animate);
      if (!isVisible || !pageVisible) return;

      const t = clock.getElapsedTime();

      // Smooth damped pointer response + restrained architectural drift
      root.rotation.y += (targetRotY + Math.sin(t * 0.32) * 0.035 - root.rotation.y) * 0.05;
      root.rotation.x += (targetRotX - root.rotation.x) * 0.05;

      // Gentle parcel suspension lift
      parcelGroup.position.y = 0.72 + Math.sin(t * 0.9) * 0.035;

      // Smooth eased transport signal along the recovery arc
      const progress = (t * 0.22) % 1;
      const eased = progress < 0.5
        ? 2 * progress * progress
        : 1 - Math.pow(-2 * progress + 2, 2) / 2;
      curve.getPointAt(eased, posTmp);
      beacon.position.copy(posTmp);

      if (eased < 0.48) {
        colorTmp.copy(cFail).lerp(cMid, eased / 0.48);
      } else {
        colorTmp.copy(cMid).lerp(cOk, (eased - 0.48) / 0.52);
      }
      haloMat.color.copy(colorTmp);

      // Subtle pulse at verified destination pad when beacon nears arrival
      const arrival = Math.max(0, 1 - Math.abs(eased - 0.96) * 10);
      destCore.scale.setScalar(1 + arrival * 0.26);

      renderer.render(scene, camera);
    };
    animate();

    return () => {
      window.cancelAnimationFrame(rafId);
      resizeObserver.disconnect();
      intersectionObserver.disconnect();
      document.removeEventListener("visibilitychange", onVisibilityChange);
      container.removeEventListener("pointermove", onPointerMove);
      container.removeEventListener("pointerleave", onPointerLeave);
      renderer.domElement.removeEventListener("webglcontextlost", handleContextLost);
      for (const item of disposables) {
        item.dispose();
      }
      renderer.dispose();
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, [onError]);

  return (
    <div
      ref={containerRef}
      className={`aspect-[4/3] w-full ${className}`}
      role="img"
      aria-label="Interactive stylized 3D logistics scene showing a delivery parcel and curved recovery path from failed attempt to verified destination"
    />
  );
}
