# Inspection dashboard

Browser-based 3D viewer for reviewing an inspection after the flight.

- Load the aircraft surface model (`.obj`), the camera poses (`.json`, a `cameras` list with positions) and the photos.
- Each photo's camera position is marked on the aircraft, so findings can be reviewed by location.
- A320 fuselage frame stations are drawn as a wireframe reference.
- **Next / Prev photo** steps through the images; **Toggle view** switches the camera mode.

```bash
npm install
npm run dev      # Express serves index.html on http://localhost:3000
```

Built with three.js (OBJLoader, OrbitControls, FlyControls) and Express. Developed by Jorge Askur and Noé S. Sánchez for AIRDX.
