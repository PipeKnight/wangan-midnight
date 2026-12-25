"""Test driver for the PS2_DRIVE hook (patches/test-driver.patch). tools/run.py --pilot starts it.

snap FIRST LAST STEP   hold the accelerator and save guest memory every STEP frames, to find addresses
log                    leave the pad alone and write every car's position to cars.txt
race LINE [PACE] [LOOK] [RIVAL] [LANE]   follow LINE from tools/road.py; PACE scales the rival's best speed there, LOOK is the
                       preview in s (below 0: follow the bend of an exact line instead, firmness in rad/s), RIVAL the slot of the rival's car (1 or 2, see docs/STATUS.md),
                       LANE the preferred distance from the line in m
pedals THROTTLE BRAKE  hold Cross and Square at these pressures (0 to 255) and write the speed in km/h to speed.txt
"""
import math
from pathlib import Path
import struct
import sys

# SLPS-20185 v1.02: centre of each car as floats x, y, z in metres. The player is first, then the rivals met so far, then traffic.
CARS, STRIDE, COUNT = 0x715560, 0xB70, 9
SIGN = -1  # the stick direction that increases atan2(dz, dx)
CROSS, SQUARE = 1 << 14, 1 << 15
GAUGES, FULL = 0x724C94, 5000000  # player, rivals 1 and 2 as integers; valid during a battle


class Hook:
    def __init__(self, folder):
        self.commands = open(folder / "commands", "wb", 0)
        self.replies = open(folder / "replies", "rb")

    def frame(self):
        header = self.replies.read(8)
        return struct.unpack("<Q", header)[0] if len(header) == 8 else None

    def read(self, address, size):
        self.commands.write(b"R" + struct.pack("<II", address, size))
        return self.replies.read(size)

    def pad(self, buttons, stick=128, brake=0):
        self.commands.write(b"G" + struct.pack("<HBB", buttons, stick, brake))


def table(hook, line):
    """The car table sits a few words lower in Time Attack. Take the address that puts the player on the road."""
    for shift in (0, -0x20, -0x30, -0x10, 0x10, 0x20):
        spots = cars(hook, CARS + shift)
        if not all(math.isfinite(v) for spot in spots for v in spot):  # a neighbouring address, not the table
            continue
        x, _, z = spots[0]
        if min(math.dist(point, (x, z)) for point in line.points) < 15:
            return CARS + shift
    return None


def cars(hook, address=CARS):
    data = hook.read(address, STRIDE * COUNT)
    return [struct.unpack_from("<3f", data, i * STRIDE) for i in range(COUNT)]


def gauges(hook):
    return " ".join(f"{v / FULL:.3f}" for v in struct.unpack("<3i", hook.read(GAUGES, 12)))


def log(hook, folder):
    with open(folder / "cars.txt", "w") as out:
        while (frame := hook.frame()) is not None:
            out.write(f"{frame} " + " ".join(f"{v:.2f}" for car in cars(hook) for v in car) + "\n")
            hook.pad(0)


class Line:
    def __init__(self, path):
        raw = [tuple(map(float, row.split())) for row in Path(path).read_text().splitlines()]
        self.points, self.room = [raw[0][:2]], [raw[0][2:]]
        for point in raw:  # even spacing keeps the curvature estimate stable
            if math.dist(point[:2], self.points[-1]) >= 2:
                self.points.append(point[:2])
                self.room.append(point[2:])
        self.at = None
        self.bend = [self.curve(i) for i in range(len(self.points))]

    def curve(self, i):
        p = self.points
        a, b, c = p[max(0, i - 6)], p[i], p[min(len(p) - 1, i + 6)]
        turn = math.remainder(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]), math.tau)
        return turn / max(1.0, (math.dist(a, b) + math.dist(b, c)) / 2)

    def extend(self, where):
        """Follow the rival live once the recorded road ends."""
        end = self.points[-1]
        if 2 <= math.dist(where, end) < 12 and (where[0] - end[0]) * (end[0] - self.points[-4][0]) + (where[1] - end[1]) * (end[1] - self.points[-4][1]) > 0:
            self.points.append(where)
            self.room.append((-3.4, 0.4))
            self.bend.append(0.0)
            for i in range(len(self.points) - 8, len(self.points)):
                self.bend[i] = self.curve(i)

    def locate(self, where):
        if self.at is None:  # a lap passes the start twice: take the first of equally near points
            gaps = [math.dist(point, where) for point in self.points]
            near = min(gaps)
            self.at = next(i for i, gap in enumerate(gaps) if gap < near + 3)
            return self.at
        window = range(max(0, self.at - 10), min(len(self.points), self.at + 60))
        self.at = min(window, key=lambda i: math.dist(self.points[i], where))
        return self.at

    def side(self, i, where):
        """Signed distance from the line at point i, positive to the left of travel in (x, z)."""
        a, b = self.points[max(0, i - 1)], self.points[min(len(self.points) - 1, i + 1)]
        length = math.dist(a, b) or 1.0
        return ((b[0] - a[0]) * (where[1] - a[1]) - (b[1] - a[1]) * (where[0] - a[0])) / length

    def ahead(self, metres, shift):
        i = self.at
        while i < len(self.points) - 1 and metres > 0:
            metres -= math.dist(self.points[i], self.points[i + 1])
            i += 1
        a, b = self.points[max(0, i - 1)], self.points[min(len(self.points) - 1, i + 1)]
        length = math.dist(a, b) or 1.0
        # Past the end of the known road, carry straight on.
        more = max(0.0, metres) if i == len(self.points) - 1 else 0.0
        ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        return self.points[i][0] + ux * more - uz * shift, self.points[i][1] + uz * more + ux * shift


def steer(line, me, yaw, rate, v, shift, look):
    """Stick value for the line. Measured in stage 1: the stick has a dead zone of 12, then the car turns by GAIN(v) rad/s per
    unit, about 0.25 s later. So aim from where the car will be by then."""
    delay = 0.25
    x = me[0] + v * delay * math.cos(yaw + rate * delay / 2)
    z = me[1] + v * delay * math.sin(yaw + rate * delay / 2)
    tx, tz = line.ahead(v * delay + 6 + look * v, shift)
    error = math.remainder(math.atan2(tz - z, tx - x) - yaw - rate * delay, math.tau)
    wish = 2 * v * math.sin(max(-1.5, min(1.5, error))) / max(6.0, math.hypot(tx - x, tz - z))
    wish += 0.25 * (wish - rate)
    amount = abs(wish) / (0.0018 + 0.2 / max(v, 12.0))
    if amount < 1:
        return 128
    return max(0, min(255, round(128 + SIGN * math.copysign(min(127, 12 + amount), wish))))


def follow(line, me, yaw, rate, v, shift, firm):
    """Stick value from the bend of the road plus corrections for angle and distance, where the car will be after the delay.
    Unlike steer() it does not cut bends, so it needs a smooth, exact line. FIRM is the correction speed in rad/s."""
    delay = 0.25
    heading = yaw + rate * delay
    spot = me[0] + v * delay * math.cos(yaw + rate * delay / 2), me[1] + v * delay * math.sin(yaw + rate * delay / 2)
    last = len(line.points) - 1
    i = min(range(line.at, min(last, line.at + 40) + 1), key=lambda k: math.dist(line.points[k], spot))
    a, b = line.points[max(0, i - 2)], line.points[min(last, i + 2)]
    angle = math.remainder(math.atan2(b[1] - a[1], b[0] - a[0]) - heading, math.tau)
    away = max(-3.0, min(3.0, shift - line.side(i, spot)))
    near = line.bend[max(0, i - 5):i + 6]
    wish = v * sum(near) / len(near) + 2 * firm * angle + firm ** 2 * away / max(v, 15.0)
    amount = abs(wish) / (0.0018 + 0.2 / max(v, 12.0))
    if amount < 1:
        return 128
    return max(0, min(255, round(128 + SIGN * math.copysign(min(127, 12 + amount), wish))))


def race(hook, folder, path, pace=1.0, look=0.35, rival=1, lane=0.0):
    pace, look, rival, lane = float(pace), float(look), int(rival), float(lane)
    line = Line(path)
    last = yaw = before = None
    rate, address = 0.0, None
    shift, stuck, back, held = 0.0, 0, 0, None
    with open(folder / "inputs.txt", "w") as inputs, open(folder / "pilot.txt", "w") as out, open(folder / "cars.txt", "w") as track:
        while (frame := hook.frame()) is not None:
            address = address or table(hook, line)
            data = cars(hook, address or CARS)
            track.write(f"{frame} " + " ".join(f"{v:.2f}" for car in data for v in car) + "\n")
            spots = [(x, z) for x, _, z in data]
            me = spots[0]
            vx, vz = ((me[0] - last[0]) * 60, (me[1] - last[1]) * 60) if last else (0.0, 0.0)
            last = me
            v = math.hypot(vx, vz)
            if v > 120:  # the cars are placed anew between scenes
                v, vx, vz, yaw = 0.0, 0.0, 0.0, None
                line.at = None
            line.extend(spots[rival])
            at = line.locate(me)
            heading = math.atan2(vz, vx) if v > 3 else yaw
            if yaw is not None and heading is not None:
                rate += 0.3 * (math.remainder(heading - yaw, math.tau) * 60 - rate)
            yaw = heading
            # Choose the clear lane nearest to the line and to the car, among the positions the road allows.
            here, blocks, low, high = line.side(at, me), [], -3.0, 1.0
            for i, spot in enumerate(spots):
                if i == 0 or yaw is None or before is None or math.dist(spot, me) > (220 if look > 0 else 420):
                    continue
                gap = (spot[0] - me[0]) * math.cos(yaw) + (spot[1] - me[1]) * math.sin(yaw)
                closing = v - math.dist(spot, before[i]) * 60
                wait = max(0.0, gap - 5) / max(closing, 0.1)
                if gap < -5 or (wait > 6 and gap > 12) or (closing < 1 and gap > 7):  # do not weave behind a car that is not getting closer
                    continue
                near = min(range(at, min(len(line.points), at + (115 if look > 0 else 190))), key=lambda k: math.dist(line.points[k], spot))
                if abs(offset := line.side(near, spot)) < 10:
                    blocks.append((offset, math.exp(-min(wait, 6) / 2.5), gap))
            before = spots
            if line.room[at]:
                rooms = line.room[at:at + max(50, int(v * 1.5))]  # three seconds, so that a lane that ends is left in time
                low, high = max(r[0] for r in rooms), min(r[1] for r in rooms)
            spots_wide = [low + 0.4 * k for k in range(int(max(0.0, high - low) / 0.4) + 1)]
            def cost(s):
                through = sum(80 for b, _, gap in blocks if gap < 6 + 0.6 * v and min(s, here) + 1 < b < max(s, here) - 1)
                return abs(s - lane) + 0.4 * abs(s - here) + through + sum(60 * near * max(0.0, 2.9 - abs(s - b)) for b, near, _ in blocks)
            want = min(spots_wide, key=cost)
            shift += max(-0.09, min(0.09, want - shift))
            limit, gone = 99.0, 0.0
            for i in range(at, len(line.points) - 1):
                top = line.room[i][2] if len(line.room[i]) > 2 and line.room[i][2] else math.sqrt(26 / max(1e-4, abs(line.bend[i])))
                limit = min(limit, math.sqrt((pace * top) ** 2 + 2 * 8 * max(0.0, gone - 4)))
                gone += 2
                if gone > 260:
                    break
            if cost(want) > 80:  # no clear lane: follow instead of hitting someone
                limit = min(limit, v - 1)
            stick = 128 if yaw is None else steer(line, me, yaw, rate, v, shift, look) if look > 0 else follow(line, me, yaw, rate, v, shift, -look)
            buttons = SQUARE if v > limit + 2 else CROSS if v < limit else 0
            stuck = stuck + 1 if v < 2 and at > 5 else 0
            if stuck > 60:
                stuck, back = 0, 70
            if back:
                back -= 1
                buttons, stick = SQUARE, 255 - stick
            left = gauges(hook) if frame % 30 == 0 else ""  # memory can only be read before the pad is set
            hook.pad(buttons, stick)
            if (buttons, stick) != held:
                held = buttons, stick
                inputs.write(f"{frame} {buttons} {stick}\n")
            if frame % 30 == 0:
                out.write(f"{frame} at {at}/{len(line.points)} v {v * 3.6:.0f} limit {limit * 3.6:.0f} off {line.side(at, me):.1f} blocks {[round(b, 1) for b, _, _ in blocks]} room {low:.1f},{high:.1f} shift {shift:.1f} "
                          f"stick {stick} buttons {buttons:04x} rival {math.dist(me, spots[rival]):.0f} gauges {left}\n")


def pedals(hook, folder, throttle, brake):
    last = None
    with open(folder / "speed.txt", "w") as out:
        while (frame := hook.frame()) is not None:
            me = cars(hook)[0]
            out.write(f"{frame} {math.dist(me, last) * 216 if last else 0:.2f}\n")
            last = me
            if throttle:
                hook.commands.write(b"P" + struct.pack("<BB", 14, throttle))
            hook.pad((CROSS if throttle else 0) | (SQUARE if brake else 0), 128, brake)


def snap(hook, folder, first, last, step):
    while (frame := hook.frame()) is not None:
        if first <= frame <= last and (frame - first) % step == 0:
            (folder / f"ram_{frame:05d}.bin").write_bytes(hook.read(0, 32 << 20))
        hook.pad(CROSS)


if __name__ == "__main__":
    folder, mode, *rest = sys.argv[1:]
    try:
        {"snap": snap, "log": log, "race": race, "pedals": pedals}[mode](Hook(Path(folder)), Path(folder), *(int(v) if v.isdigit() else v for v in rest))
    except (BrokenPipeError, ConnectionResetError):
        pass
