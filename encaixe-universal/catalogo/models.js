/* Encaixe Universal: modelos 3D paramétricos das oito peças.
   Unidades em mm, eixo Y para cima. Cada modelo recebe a espessura t da chapa e
   devolve { g: THREE.Group, anim(p) } com p de 0 (desmontado) a 1 (montado).
   As malhas com userData.print = true são as partes plásticas (exportadas em STL).
   Autor: ⧉ Samblador (Claude Opus 5.5, Anthropic). */
(function (root) {
function makeModels(THREE) {
  const sm = (a, b, p) => { const x = Math.min(1, Math.max(0, (p - a) / (b - a))); return x * x * (3 - 2 * x); };
  const M = {
    pl: new THREE.MeshStandardMaterial({ color: 0x1f4fd6, roughness: .45, metalness: .05 }),
    pl2: new THREE.MeshStandardMaterial({ color: 0x5f82f2, roughness: .5 }),
    glass: new THREE.MeshStandardMaterial({ color: 0x1f4fd6, roughness: .3, transparent: true, opacity: .25, depthWrite: false }),
    mdf: new THREE.MeshStandardMaterial({ color: 0xd8b083, roughness: .9 }),
    ac: new THREE.MeshStandardMaterial({ color: 0xe0531a, roughness: .4 }),
    steel: new THREE.MeshStandardMaterial({ color: 0xc4c8cf, roughness: .25, metalness: .85 }),
    tpu: new THREE.MeshStandardMaterial({ color: 0x2a2a2e, roughness: .95 }),
    cord: new THREE.MeshStandardMaterial({ color: 0xe0531a, roughness: .6 })
  };
  const PRINT = { pl: 1, pl2: 1, glass: 1, ac: 1, tpu: 1 };
  const mesh = (geo, k) => { const m = new THREE.Mesh(geo, M[k]); m.userData.print = !!PRINT[k]; return m; };
  const bx = (x0, x1, y0, y1, z0, z1, k) => {
    const m = mesh(new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)), k);
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return m;
  };
  const grp = (...a) => { const g = new THREE.Group(); a.forEach(o => g.add(o)); return g; };
  const ext = (pts, depth, z0, k) => {
    const s = new THREE.Shape(); s.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
    const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false }); g.translate(0, 0, z0); return mesh(g, k);
  };
  const pinZ = (x, y, len, r, k) => { const m = mesh(new THREE.CylinderGeometry(r, r, len, 20), k); m.rotation.x = Math.PI / 2; m.position.set(x, y, 0); return m; };

  /* 1. Garra Espiral: cantoneira com duas luvas, cada uma com dois cames log-espirais */
  function garra(t) {
    const B = 10 * Math.PI / 180, K = Math.tan(B), R0 = 10, RM = 16, TH = Math.log(RM / R0) / K;
    const D = t <= 14.5 ? 34.5 : 45;
    let rc = (D - t) / (2 * Math.cos(B)); rc = Math.min(RM, Math.max(R0, rc));
    const rot = B - Math.log(rc / R0) / K;
    const W = D + 2 * RM + 8, hw = W / 2, sl = t / 2 + 0.6;
    function camMesh(mir) {
      const P = [];
      for (let i = 0; i <= 40; i++) { const th = TH * i / 40, r = R0 * Math.exp(K * th); P.push([r * Math.cos(-th), r * Math.sin(-th)]); }
      const a1 = -(TH + .45), span = 2 * Math.PI - .9 - TH;
      for (let i = 0; i <= 24; i++) { const a = a1 - span * i / 24; P.push([6 * Math.cos(a), 6 * Math.sin(a)]); }
      if (mir) P.forEach(q => q[0] = -q[0]);
      return ext(P, 25, -12.5, 'pl');
    }
    function sleeve() {
      const g = new THREE.Group();
      for (const z of [-15.5, 12.5]) { g.add(bx(-hw, -sl, -30, 30, z, z + 3, 'glass')); g.add(bx(sl, hw, -30, 30, z, z + 3, 'glass')); }
      g.add(bx(-hw, -hw + 4, -30, 30, -12.5, 12.5, 'pl'), bx(hw - 4, hw, -30, 30, -12.5, 12.5, 'pl'));
      g.add(bx(-hw, hw, -30, -24, -15.5, 15.5, 'pl'));
      g.add(bx(-hw, -sl, 26, 30, -12.5, 12.5, 'pl'), bx(sl, hw, 26, 30, -12.5, 12.5, 'pl'));
      g.add(bx(-hw + 8, -sl - 3, 30, 33, -6, 6, 'ac'));
      const cams = [];
      for (const s of [-1, 1]) {
        const pv = new THREE.Group(); pv.position.set(s * D / 2, 0, 0); pv.add(camMesh(s > 0)); g.add(pv); cams.push(pv);
        g.add(pinZ(s * D / 2, 0, 34, 1.5, 'steel'));
      }
      const sheet = bx(-t / 2, t / 2, -24, 80, -45, 45, 'mdf'); g.add(sheet);
      const set = (open, drop) => { cams[0].rotation.z = -rot - open; cams[1].rotation.z = rot + open; sheet.position.y = drop; };
      return { g, set };
    }
    const s1 = sleeve(), s2 = sleeve();
    s2.g.rotation.z = -Math.PI / 2; s2.g.position.set(hw + 30, hw - 30, 0);
    const g = grp(s1.g, s2.g);
    return { g, dir: [.35, .35, 1], anim(p) {
      s1.set(.55 * (1 - sm(.35, .5, p)), 90 * (1 - sm(0, .35, p)));
      s2.set(.55 * (1 - sm(.85, 1, p)), 90 * (1 - sm(.5, .85, p)));
    } };
  }

  /* 2. Catavento com Chave-Mestra: nó de vértice com três canais em catavento */
  function catavento(t) {
    const s = 38, L = 110;
    const A = bx(0, t, 0, L, t, L, 'mdf'), Bp = bx(t, L, 0, t, 0, L, 'mdf'), C = bx(0, L, t, L, 0, t, 'mdf');
    const node = grp(
      bx(-3, 0, -3, s, -3, s, 'pl'), bx(-3, s, -3, 0, -3, s, 'pl'), bx(-3, s, -3, s, -3, 0, 'pl'),
      bx(0, t, 0, t, 0, t, 'pl'),
      bx(t, t + 3, t, s, t, s, 'pl2'), bx(t, s, t, t + 3, t, s, 'pl2'), bx(t, s, t, s, t, t + 3, 'pl2'));
    const key = ext([[0, 0], [6, 0], [6, 30], [3, 30]], 8, 0, 'ac'); key.position.set(-9, 6, s - 16);
    const ga = grp(A), gb = grp(Bp), gc = grp(C);
    return { g: grp(node, ga, gb, gc, key), dir: [-1, .5, -1], anim(p) {
      ga.position.y = 130 * (1 - sm(0, .25, p));
      gb.position.z = 130 * (1 - sm(.25, .5, p));
      gc.position.x = 130 * (1 - sm(.5, .75, p));
      key.position.y = 6 + 60 * (1 - sm(.8, 1, p));
    } };
  }

  /* 3. Cunha de Gravidade: corpo em C na borda da lateral, cunha de 6° sob a prateleira */
  function cunha(t) {
    const panel = bx(0, t, -90, 110, -70, 60, 'mdf');
    const wedge = ext([[t, -30], [t + 5, -30], [t + 8, 0], [t, 0]], 24, 33, 'ac');
    const br = grp(bx(-6, 0, -30, 0, 30, 60, 'pl'), bx(-6, t + 14, -30, 0, 60, 66, 'pl'),
      bx(t + 8, t + 14, -30, 0, 30, 60, 'pl'), bx(t + 14, t + 44, -10, 0, 30, 60, 'pl'), wedge);
    const shelf = bx(t + 0.5, 220, 0, 15, -40, 58, 'mdf');
    return { g: grp(panel, br, shelf), dir: [.5, -.25, 1], anim(p) {
      const a = sm(0, .3, p), b = sm(.3, .65, p), c = sm(.65, .9, p);
      br.position.z = 90 * (1 - a);
      wedge.position.y = 6 * (1 - c);
      shelf.position.y = 80 * (1 - b) + 6 * (1 - c);
    } };
  }

  /* 4. Laço Tensegrity: oito cantoneiras e dois anéis de cordão */
  function laco(t) {
    const X = 80, Y = 50, Z = 60, parts = [];
    const add = (m, n) => { const g = grp(m); g.userData.n = n; parts.push(g); return g; };
    add(bx(-X, X, -Y, -Y + t, -Z, Z, 'mdf'), [0, -1, 0]); add(bx(-X, X, Y - t, Y, -Z, Z, 'mdf'), [0, 1, 0]);
    add(bx(-X, X, -Y + t, Y - t, Z - t, Z, 'mdf'), [0, 0, 1]); add(bx(-X, X, -Y + t, Y - t, -Z, -Z + t, 'mdf'), [0, 0, -1]);
    add(bx(-X, -X + t, -Y + t, Y - t, -Z + t, Z - t, 'mdf'), [-1, 0, 0]); add(bx(X - t, X, -Y + t, Y - t, -Z + t, Z - t, 'mdf'), [1, 0, 0]);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) {
      const cx = sx * X, cy = sy * Y, cz = sz * Z, c = 24;
      add(grp(bx(cx, cx + sx * 3, cy + sy * 3, cy - sy * c, cz + sz * 3, cz - sz * c, 'pl'),
        bx(cx + sx * 3, cx - sx * c, cy, cy + sy * 3, cz + sz * 3, cz - sz * c, 'pl'),
        bx(cx + sx * 3, cx - sx * c, cy + sy * 3, cy - sy * c, cz, cz + sz * 3, 'pl')), [sx * .7, sy * .7, sz * .7]);
    }
    const rings = [];
    for (const yy of [-Y + 12, Y - 12]) {
      const o = 4.4, r = 8, P = [];
      const cs = [[X + o - r, Z + o - r, 0], [-(X + o - r), Z + o - r, Math.PI / 2], [-(X + o - r), -(Z + o - r), Math.PI], [X + o - r, -(Z + o - r), 1.5 * Math.PI]];
      for (const [cx, cz, a0] of cs) for (let i = 0; i <= 6; i++) { const a = a0 + i / 6 * Math.PI / 2; P.push(new THREE.Vector3(cx + r * Math.cos(a), yy, cz + r * Math.sin(a))); }
      const tube = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, true, 'catmullrom', 0), 240, 1.2, 8, true), 'cord');
      const g = grp(tube); rings.push(g);
    }
    const cleat = bx(X + 3, X + 9, Y - 20, Y - 4, Z - 30, Z - 14, 'ac');
    rings[1].add(cleat);
    return { g: grp(...parts, ...rings), dir: [1, .7, 1.3], anim(p) {
      const a = sm(.1, .9, p), d = 30 * (1 - a);
      parts.forEach(g => { const n = g.userData.n; g.position.set(n[0] * d, n[1] * d, n[2] * d); });
      rings.forEach(g => { const k = 1 + .4 * (1 - a); g.scale.set(k, 1, k); g.position.y = (g === rings[0] ? -1 : 1) * d; g.visible = p > .08; });
    } };
  }

  /* 5. Catraca Vernier: mandíbula deslizante numa cremalheira de 1,5 mm */
  function catraca(t) {
    const P = [[4, -6], [46, -6]];
    for (let x = 46; x > 4.01; x -= 1.5) { P.push([x, -1.5]); P.push([x - 1.5, -3]); }
    P.push([4, -6]);
    const rack = ext(P, 2, 12, 'pl2');
    const slider = grp(bx(0, 1.6, 2, 38, -12, 12, 'tpu'), bx(1.6, 7.6, 0, 40, -12, 12, 'pl'), bx(1.6, 9.6, -8, 2, 14, 18, 'pl'),
      bx(2, 3.5, -3, -1.5, 13, 14, 'ac'), bx(4.5, 6, -3, -1.5, 13, 14, 'ac'), bx(7, 8.5, -3, -1.5, 13, 14, 'ac'),
      bx(2.6, 6.6, 40, 44, -4, 4, 'ac'));
    const sheet = bx(0, t, 0, 120, -50, 50, 'mdf');
    const g = grp(bx(-8, 48, -6, 0, -12, 12, 'pl'), bx(-8, 0, 0, 40, -12, 12, 'pl'), rack, slider, sheet);
    return { g, dir: [.5, .4, 1], anim(p) {
      sheet.position.y = 100 * (1 - sm(0, .4, p));
      const v = 18 * (1 - sm(.45, .85, p)); slider.position.x = t + Math.round(v / 1.5) * 1.5;
    } };
  }

  /* 6. Bico de Pato: alavanca de ponto morto disparada pela chapa */
  function bico(t) {
    const xf = t + 64, yk = 22, Lk = 56.4 / (2 * Math.cos(3 * Math.PI / 180));
    const jaw = grp(bx(0, 1.6, 4, 40, -10, 10, 'tpu'), bx(1.6, 7.6, 2, 42, -10, 10, 'pl'));
    const l1 = bx(-Lk / 2, Lk / 2, -2.5, 2.5, -8, 8, 'pl2'), l2 = bx(-Lk / 2, Lk / 2, -2.5, 2.5, -8, 8, 'pl2');
    const pins = [0, 1, 2].map(() => pinZ(0, 0, 22, 2.2, 'ac'));
    const trig = bx(.5, t - .5, -4, -1, -8, 8, 'ac');
    const sheet = bx(0, t, -1, 120, -40, 40, 'mdf');
    const g = grp(bx(-14, t + 72, -10, -4, -10, 10, 'pl'), bx(-8, 0, -4, 44, -10, 10, 'pl'), bx(t + 64, t + 70, -4, 44, -10, 10, 'pl'),
      jaw, l1, l2, ...pins, trig, sheet);
    return { g, dir: [.3, .4, 1], anim(p) {
      sheet.position.y = 100 * (1 - sm(0, .5, p));
      trig.position.y = -2 * sm(.45, .5, p);
      const a = (22 - 25 * sm(.5, .62, p)) * Math.PI / 180;
      const xj = xf - 2 * Lk * Math.cos(a), kx = xj + Lk * Math.cos(a), ky = yk + Lk * Math.sin(a);
      jaw.position.x = xj - 7.6;
      l1.position.set((xj + kx) / 2, (yk + ky) / 2, 0); l1.rotation.z = a;
      l2.position.set((kx + xf) / 2, (ky + yk) / 2, 0); l2.rotation.z = -a;
      pins[0].position.set(xj, yk, 0); pins[1].position.set(kx, ky, 0); pins[2].position.set(xf, yk, 0);
    } };
  }

  /* 7. Élitro: dois módulos unidos por lâminas elípticas do besouro */
  function elitro(t) {
    const lobe = (x, z, y0, y1, k) => { const m = mesh(new THREE.CylinderGeometry(1, 1, y1 - y0, 28), k); m.scale.set(9, 1, 5); m.position.set(x, (y0 + y1) / 2, z); return m; };
    const xi = t + 6;
    const A = grp(bx(-6, xi, -20, -6, -20, 20, 'pl'), bx(-6, 0, -6, 30, -20, 20, 'pl'), bx(t, t + 6, -6, 30, -20, 20, 'pl'),
      lobe(xi, -15, -20, -6, 'pl'), lobe(xi, 5, -20, -6, 'pl'));
    const yb = -14;
    const Bm = grp(bx(xi, xi + 20, -20, yb + t + 6, -20, 20, 'pl2'), bx(xi + 20, xi + 50, -20, yb, -20, 20, 'pl2'), bx(xi + 20, xi + 50, yb + t, yb + t + 6, -20, 20, 'pl2'),
      lobe(xi, -5, -20, -6, 'pl2'), lobe(xi, 15, -20, -6, 'pl2'));
    const sA = bx(0, t, -6, 140, -50, 50, 'mdf'), sB = bx(xi + 20, 190, yb, yb + t, -50, 50, 'mdf');
    return { g: grp(A, Bm, sA, sB), dir: [.6, .5, 1], anim(p) {
      Bm.position.z = 80 * (1 - sm(0, .4, p));
      sA.position.y = 110 * (1 - sm(.4, .7, p));
      sB.position.x = 110 * (1 - sm(.7, 1, p));
    } };
  }

  /* 8. Lâmina Origami: lâmina de PP de 1,2 mm dobrada em U com dentes */
  function origami(t) {
    const h = 30;
    const lf = grp(bx(-h, 0, -1.2, 0, -25, 25, 'pl'), bx(-h + 4, -h + 8, 0, 1, -15, -5, 'ac'), bx(-h + 4, -h + 8, 0, 1, 5, 15, 'ac'));
    const rf = grp(bx(0, h, -1.2, 0, -25, 25, 'pl'), bx(h - 8, h - 4, 0, 1, -15, -5, 'ac'), bx(h - 8, h - 4, 0, 1, 5, 15, 'ac'));
    rf.position.x = t;
    const clip = grp(bx(0, t, -1.2, 0, -25, 25, 'pl'), lf, rf);
    const sheet = bx(0, t, 0, 120, -50, 50, 'mdf');
    return { g: grp(clip, sheet), dir: [.5, .1, 1], anim(p) {
      const f = sm(0, .45, p); lf.rotation.z = -Math.PI / 2 * f; rf.rotation.z = Math.PI / 2 * f;
      clip.position.y = -70 * (1 - sm(.5, 1, p));
    } };
  }

  const B = { 'garra-espiral': garra, 'catavento': catavento, 'cunha-gravidade': cunha, 'laco-tensegrity': laco,
    'catraca-vernier': catraca, 'bico-de-pato': bico, 'elitro': elitro, 'lamina-origami': origami };
  return { ids: Object.keys(B), build: (id, t) => B[id](t) };
}
if (typeof module !== 'undefined' && module.exports) module.exports = makeModels; else root.makeModels = makeModels;
})(this);
