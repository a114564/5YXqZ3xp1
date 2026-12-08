const http = require("http");
const crypto = require("crypto");

const vehicles = [
  { id: 1, nickName: "The Lisa Marie", vin: "4M2DV11W4RDJ53329", make: "Mercury", model: "Villager", year: "1994", miles: 159864 },
  { id: 2, nickName: "Dolly", vin: "JN8AZ2KR1AT169594", make: "Nissan", model: "Cube", year: "2010", miles: 59000 }
];

function send(res, status, body) {
  if (body === undefined) {
    res.writeHead(status);
    return res.end();
  }
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(body, null, 2));
}

function readBody(req, cb) {
  let data = "";
  req.on("data", (c) => (data += c));
  req.on("end", () => {
    try { cb(data ? JSON.parse(data) : {}); } catch (e) { cb(null); }
  });
}

const server = http.createServer((req, res) => {
  const method = req.method;
  const path = (req.url || "/").split("?")[0].replace(/\/+$/, "") || "/";
  const idMatch = path.match(/^\/vehicles\/([^/]+)$/);

  // @endpoint GET /vehicles
  if (method === "GET" && path === "/vehicles") {
    return send(res, 200, vehicles);
  }

  // @endpoint POST /vehicles
  if (method === "POST" && path === "/vehicles") {
    return readBody(req, (b) => {
      if (!b || !b.vin) {
        return send(res, 400, { message: "Request body missing required attribute: vin" });
      }
      const existing = vehicles.find((v) => v.vin === b.vin);
      if (existing) {
        return send(res, 409, { message: "Vehicle with VIN " + b.vin + " already exists. Existing vehicle ID: " + existing.id });
      }
      return send(res, 201, {
        id: crypto.randomUUID(),
        nickName: b.nickName,
        vin: b.vin,
        make: b.make,
        model: b.model,
        year: b.year,
        miles: String(b.miles !== undefined ? Number(b.miles).toLocaleString("en-US") : "")
      });
    });
  }

  // @endpoint GET /vehicles/:id
  if (method === "GET" && idMatch) {
    const v = vehicles.find((x) => String(x.id) === idMatch[1]);
    if (!v) return send(res, 404, { message: "Vehicle with id: " + idMatch[1] + " not found." });
    return send(res, 200, v);
  }

  // @endpoint PATCH /vehicles/:id
  if (method === "PATCH" && idMatch) {
    return readBody(req, (b) => {
      if (!b || typeof b !== "object" || Array.isArray(b)) {
        return send(res, 400, { message: "Bad request body." });
      }
      const v = vehicles.find((x) => String(x.id) === idMatch[1]) || vehicles[0];
      return send(res, 200, Object.assign({}, v, b, { id: v.id }));
    });
  }

  // @endpoint DELETE /vehicles/:id
  if (method === "DELETE" && idMatch) {
    return send(res, 204);
  }

  return send(res, 404, { message: "Not found" });
});

server.listen(process.env.PORT || 4501);
