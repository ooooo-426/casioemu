#!/usr/bin/env python3
# 复刻前端 BinReader，把 con_fig.bin 解析成与 82es 同构的 config.json
import struct, json, sys, os

class BinReader:
    def __init__(self, b):
        self.b = b; self.o = 0; self.eof = False
    @property
    def remain(self): return len(self.b) - self.o
    def has(self, n): return self.o + n <= len(self.b)
    def u8(self):
        if not self.has(1): self.eof = True; return 0
        v = self.b[self.o]; self.o += 1; return v
    def u16(self):
        if not self.has(2): self.eof = True; return 0
        v = struct.unpack_from('<H', self.b, self.o)[0]; self.o += 2; return v
    def i32(self):
        if not self.has(4): self.eof = True; return 0
        v = struct.unpack_from('<i', self.b, self.o)[0]; self.o += 4; return v
    def u64(self):
        if not self.has(8): self.eof = True; return 0
        v = struct.unpack_from('<Q', self.b, self.o)[0]; self.o += 8; return v
    def f64(self):
        if not self.has(8): self.eof = True; return 1.0
        v = struct.unpack_from('<d', self.b, self.o)[0]; self.o += 8; return v
    def bool(self): return self.u8() != 0
    def str(self):
        n = self.u64()
        if n > self.remain or n < 0: self.eof = True; return ''
        s = self.b[self.o:self.o+n].decode('utf-8', errors='replace'); self.o += n; return s
    def vec(self):
        n = self.u64()
        if n < 0 or n > 1_000_000: self.eof = True; return []
        return list(range(n))

def parse(path):
    r = BinReader(open(path, 'rb').read())
    header = r.str()
    ver = 0
    import re
    m = re.search(r'v(\d+)', header)
    if m: ver = int(m.group(1))
    cfg = {'_version': ver}
    cfg['csr_mask'] = r.u16()
    cfg['hardware_id'] = r.u16()
    cfg['real_hardware'] = r.bool()
    cfg['pd_value'] = r.u8()
    buttons = []
    for _ in r.vec():
        rect = {'x': r.i32(), 'y': r.i32(), 'w': r.i32(), 'h': r.i32()}
        buttons.append({'rect': rect, 'kiko': r.i32(), 'keyname': r.str()})
    cfg['buttons'] = buttons
    sprites = {}
    for _ in r.vec():
        name = r.str()
        src = {'x': r.i32(), 'y': r.i32(), 'w': r.i32(), 'h': r.i32()}
        dest = {'x': r.i32(), 'y': r.i32(), 'w': r.i32(), 'h': r.i32()}
        sprites[name] = {'src': src, 'dest': dest}
    cfg['sprites'] = sprites
    cfg['ink_color'] = {'r': r.i32(), 'g': r.i32(), 'b': r.i32()}
    cfg['interface_path'] = r.str()
    cfg['model_name'] = r.str()
    cfg['rom_path'] = r.str()
    cfg['flash_path'] = r.str()
    cfg['enable_new_screen'] = False; cfg['is_sample_rom'] = False; cfg['legacy_ko'] = False
    cfg['u16_mode'] = cfg['hardware_id'] in (4, 5, 7)
    cfg['LARGE_model'] = True; cfg['ml620_mirroring'] = True
    cfg['extra'] = {}; cfg['status_sprite_indexes'] = {}
    cfg['screen_width'] = 0; cfg['screen_height'] = 0; cfg['screen_scale_y'] = 1.0
    cfg['status'] = []
    if r.eof: return cfg
    if ver >= 52 and r.remain >= 6:
        cfg['enable_new_screen'] = r.bool(); cfg['is_sample_rom'] = r.bool(); cfg['legacy_ko'] = r.bool()
        cfg['u16_mode'] = r.bool(); cfg['LARGE_model'] = r.bool(); cfg['ml620_mirroring'] = r.bool()
    else:
        return cfg
    if r.eof or r.remain < 8: return cfg
    for _ in r.vec():
        k = r.str(); cfg['extra'][k] = r.str()
    if r.eof: return cfg
    for _ in r.vec():
        k = r.str(); cfg['status_sprite_indexes'][k] = r.i32()
    if r.eof: return cfg
    _bs = [r.str() for _ in r.vec()]
    if r.eof: return cfg
    _bd = [r.str() for _ in r.vec()]
    if r.eof: return cfg
    for _ in r.vec():
        k = r.str(); _ = r.str()
    if r.eof: return cfg
    for _ in r.vec():
        k = r.str(); _ = r.str()
    if r.eof: return cfg
    cfg['board_path'] = r.str()
    if r.eof: return cfg
    cfg['screen_width'] = r.i32(); cfg['screen_height'] = r.i32(); cfg['screen_scale_y'] = r.f64()
    if r.eof: return cfg
    for _ in r.vec():
        cfg['status'].append({'sprite': r.str(), 'byte': r.u16(), 'bit': r.u8(), '_pad': r.u8()})
    return cfg

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('bins', nargs='+')
    ap.add_argument('--out', help='输出 config.json 路径（单文件）')
    ap.add_argument('--name', help='覆盖 model_name')
    ap.add_argument('--fmt', default='CasioEmuMsvc.ModelInfo')
    ap.add_argument('--version', type=int, default=1)
    a = ap.parse_args()
    out_cfgs = []
    for p in a.bins:
        c = parse(p)
        if a.name: c['model_name'] = a.name
        out_cfgs.append(c)
        print('==', os.path.basename(os.path.dirname(p)), 'ver', c['_version'])
        print('  hw', c['hardware_id'], 'csr', c['csr_mask'], 'real', c['real_hardware'],
              'pd', c['pd_value'], 'buttons', len(c['buttons']), 'sprites', len(c['sprites']),
              'screen', c['screen_width'], 'x', c['screen_height'], 'scale', c['screen_scale_y'])
        print('  model_name', c['model_name'], 'iface', c['interface_path'], 'rom', c['rom_path'])
    if a.out:
        c = out_cfgs[0]
        # 对齐 82es json 顶层字段顺序
        ordered = {
            'format': a.fmt, 'version': a.version, 'model_name': c['model_name'],
            'hardware_id': c['hardware_id'], 'real_hardware': 1 if c['real_hardware'] else 0,
            'pd_value': c['pd_value'], 'csr_mask': c['csr_mask'], 'legacy_ko': c['legacy_ko'],
            'is_sample_rom': c['is_sample_rom'], 'enable_new_screen': c['enable_new_screen'],
            'u16_mode': c['u16_mode'], 'LARGE_model': c['LARGE_model'],
            'ml620_mirroring': c['ml620_mirroring'], 'screen_width': c['screen_width'],
            'screen_height': c['screen_height'], 'screen_scale_y': c['screen_scale_y'],
            'ink_color': c['ink_color'], 'interface_path': c['interface_path'],
            'board_path': c.get('board_path', ''), 'rom_path': c['rom_path'],
            'flash_path': c['flash_path'], 'buttons': c['buttons'], 'sprites': c['sprites'],
            'status_sprite_indexes': c['status_sprite_indexes'], 'status': c['status'],
            'extra': c['extra'],
        }
        json.dump(ordered, open(a.out, 'w'), ensure_ascii=False, indent=2)
        print('written', a.out)
