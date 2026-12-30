"""Minimal persistent Wayland virtual pointer (zwlr_virtual_pointer_manager_v1) over the raw wire
protocol, Python stdlib only. Gives a headless compositor's seat a real pointer device for the
B03 tests. Coordinates are absolute in the compositor's logical layout."""
import os, socket, struct, time

class VirtualPointer:
    def __init__(self, runtime_dir, display):
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.connect(os.path.join(runtime_dir, display))
        self.next_id = 2
        self.buf = b''
        self.globals = {}
        reg = self._new()
        self._send(1, 1, struct.pack('<I', reg))           # wl_display.get_registry
        self._roundtrip()
        mgr = self.globals.get('zwlr_virtual_pointer_manager_v1')
        if not mgr:
            raise RuntimeError('compositor has no zwlr_virtual_pointer_manager_v1')
        self.mgr = self._new()
        self._send(reg, 0, struct.pack('<I', mgr[0]) + self._str('zwlr_virtual_pointer_manager_v1') +
                   struct.pack('<II', 1, self.mgr))          # wl_registry.bind
        self.ptr = self._new()
        self._send(self.mgr, 0, struct.pack('<II', 0, self.ptr))  # create_virtual_pointer(seat=null)
        self._roundtrip()

    def _new(self):
        i = self.next_id
        self.next_id += 1
        return i

    @staticmethod
    def _str(s):
        b = s.encode() + b'\0'
        return struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4)

    def _send(self, obj, op, payload):
        self.s.sendall(struct.pack('<II', obj, ((8 + len(payload)) << 16) | op) + payload)

    def _roundtrip(self, timeout=5.0):
        cb = self._new()
        self._send(1, 0, struct.pack('<I', cb))            # wl_display.sync
        self.s.settimeout(timeout)
        while True:
            while len(self.buf) < 8:
                chunk = self.s.recv(65536)
                if not chunk:
                    raise RuntimeError('compositor closed the connection')
                self.buf += chunk
            obj, so = struct.unpack('<II', self.buf[:8])
            size, op = so >> 16, so & 0xffff
            while len(self.buf) < size:
                self.buf += self.s.recv(65536)
            body, self.buf = self.buf[8:size], self.buf[size:]
            if obj == 1 and op == 0:                         # wl_display.error
                oid, code, n = struct.unpack('<III', body[:12])
                raise RuntimeError('wayland error on %d code %d: %s' % (oid, code, body[12:12 + n - 1]))
            if obj == 2 and op == 0:                         # wl_registry.global
                name, n = struct.unpack('<II', body[:8])
                iface = body[8:8 + n - 1].decode()
                ver = struct.unpack('<I', body[8 + n + (-n % 4):][:4])[0]
                self.globals[iface] = (name, ver)
            if obj == cb and op == 0:
                return

    def _ms(self):
        return int(time.monotonic() * 1000) & 0xffffffff

    def move_to(self, x, y, extent_w, extent_h):
        self._send(self.ptr, 1, struct.pack('<IIIII', self._ms(), int(x), int(y), int(extent_w), int(extent_h)))
        self._send(self.ptr, 4, b'')                         # frame
        self._roundtrip()

    def click(self, button=0x110):                           # BTN_LEFT
        for state in (1, 0):
            self._send(self.ptr, 2, struct.pack('<III', self._ms(), button, state))
            self._send(self.ptr, 4, b'')
            self._roundtrip()

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass
