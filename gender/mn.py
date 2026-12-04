"""Tiny Marionette client: drive headless Firefox, take screenshots."""
import base64, json, socket, sys, time
class M:
    def __init__(self, port=2828):
        for _ in range(60):
            try: self.s = socket.create_connection(("127.0.0.1", port)); break
            except OSError: time.sleep(0.5)
        self.id = 0; self._recv()
        self.cmd("WebDriver:NewSession", {"capabilities": {}})
    def _recv(self):
        buf = b""
        while b":" not in buf: buf += self.s.recv(1)
        n, rest = buf.split(b":", 1); n = int(n)
        while len(rest) < n: rest += self.s.recv(n - len(rest))
        return json.loads(rest)
    def cmd(self, name, params=None):
        self.id += 1
        msg = json.dumps([0, self.id, name, params or {}]).encode()
        self.s.sendall(str(len(msg)).encode() + b":" + msg)
        r = self._recv()
        if r[2]: raise RuntimeError(r[2])
        return r[3]
    def js(self, script, *args):
        return self.cmd("WebDriver:ExecuteScript", {"script": script, "args": list(args)}).get("value")
    def shot(self, path, selector=None):
        p = {"full": True}
        if selector:
            el = self.cmd("WebDriver:FindElement", {"using": "css selector", "value": selector})["value"]
            p = {"id": list(el.values())[0]}
        open(path, "wb").write(base64.b64decode(self.cmd("WebDriver:TakeScreenshot", p)["value"]))
