"""Materials and fixtures for the cashier side of a small grocery counter."""
from pathlib import Path
from random import Random

ASSETS = Path(__file__).resolve().parents[1] / "skins"


def materials():
    output = []
    for material, repeat, shine, specular in (("oak", "2 3", .4, .16),
                                              ("rubber", "3 4", .15, .05),
                                              ("steel", "2 3", .75, .55)):
        output.append(f'<texture name="{material}" type="2d" file="{material}.png"/>'
                      f'<material name="{material}" texture="{material}" texrepeat="{repeat}" '
                      f'shininess="{shine}" specular="{specular}"/>')
    for letter in "abcdef":
        output.append(f'<texture name="{letter}" type="cube" file="{letter}.png"/>'
                      f'<material name="{letter}" texture="{letter}" specular=".08"/>')
    return "".join(output)


def geom(x, y, z, size, finish, shape="box"):
    attr = (f'rgba="{finish} 1"' if " " in finish else f'material="{finish}"')
    values = " ".join(str(n) for n in size)
    return (f'<geom class="paint" type="{shape}" pos="{x} {y} {z}" '
            f'size="{values}" {attr}/>')


def fixtures():
    steel = ".61 .66 .68"
    white = ".96 .93 .84"
    charcoal = ".077 .092 .11"
    out = []
    # Recessed stainless conveyor trim and a bank of rollers.
    for sign in [-1, 1]:
        x = sign*.212
        out.append(geom(x, 0, .002, (.007, .214, .004), "steel"))
        for y in (-.201, -.105, .105, .201):
            out.append(geom(x, y, .006, (.0024, .0005), charcoal, "cylinder"))
        for dy in (-.214, .214):
            out.append(geom(sign*.150, dy, .004, (.06, .007, .005), steel))
        for j in range(4):
            out.append(geom(sign*.15, .196-j*.004, .001, (.047, .0013, .001), steel))
    # Steel scanner surround with a green status LED.
    for s in (-1, 1):
        out.append(geom(.049*s, .103, .003, (.004, .048, .0035), steel))
        out.append(geom(0, .103+s*.048, .003, (.053, .004, .0035), steel))
    out.append(geom(.04, .103+.048, .00665, (.005, .0016, .00025), ".03 .92 .36"))
    # Racks of impulse goods outside the motion envelope.
    rng = Random(8447)
    for side in (-1, 1):
        x = side*.302
        out.append(geom(x, .039, .008, (.062, .205, .008), "rubber"))
        for y in (-.161, .04, .239):
            out.append(geom(x, y, .03, (.062, .004, .027), "oak"))
        for dx in (-.058, .058):
            out.append(geom(x+dx, .039, .029, (.004, .205, .025), "oak"))
        for col in (-1, 1):
            for j in range(6):
                if (side, col, j) in ((-1, 1, 0), (1, -1, 2), (1, 1, 1)):
                    continue
                y = -.128 + j*.057 + .023*(j >= 3)
                px = x + col*.026 + rng.uniform(-.002, .002)
                if j < 3:
                    out.append(geom(px, y, .044, (.021, .021, .028), rng.choice("abcdef")))
                else:
                    color = rng.choice([".57 .23 .07", ".15 .27 .14", ".67 .31 .14"])
                    out.append(geom(px, y, .059, (.023, .043), color, "cylinder"))
                    out.append(geom(px, y, .102, (.023, .023, .018), color, "ellipsoid"))
                    out.append(geom(px, y, .061, (.0233, .022), white, "cylinder"))
                    for height in (.041, .081):
                        out.append(geom(px, y, height, (.0235, .0012), color, "cylinder"))
                    out.append(geom(px, y-.0235, .062, (.009, .0004, .009), color, "ellipsoid"))
                    out.append(geom(px, y, .12, (.010, .010), color, "cylinder"))
                    out.append(geom(px, y, .135, (.0115, .005), white, "cylinder"))
    # Rear steel strip, grooved counter lip and price display on a stand.
    out.append(geom(0, .248, .012, (.225, .01, .012), "steel"))
    out.append(geom(0, .248, .024, (.22, .003, .001), charcoal))
    out.append(geom(0, .298, .010, (.091, .041, .01), charcoal))
    out.append(geom(0, .298, .040, (.025, .016, .033), steel))
    out.append(geom(0, .282, .079, (.09, .015, .032), charcoal))
    out.append(geom(0, .266, .079, (.084, .002, .026), ".024 .155 .15"))
    for i in range(5):
        out.append(geom(-.072 + i*.012, .263, .079, (.003, .001, .003 + i*.003), ".3 .92 .75"))
    for j in range(8):
        out.append(geom(.017+j*.008, .263, .079, (.0015, .001, .010), white))
    # Recessed counter support and floor beyond the sales desk.
    out.append(geom(0, 0, -.155, (.359, .326, .13), charcoal))
    for i in range(-5, 6):
        for j in range(-3, 6):
            tone = ".49 .54 .52" if (i+j) % 2 else ".76 .77 .69"
            out.append(geom(i*.21, j*.21, -.299, (.104, .104, .01), tone))
    return "".join(out)
