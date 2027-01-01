"""Camera-only detailing. No additional joints, controls, or contact surfaces."""
from pathlib import Path
import math
import random
from xml.etree import ElementTree as ET

import mujoco as mj


def vector(values):
    return " ".join("%g" % x for x in values)


def detail(parent, kind, pos, size, material, **attributes):
    return ET.SubElement(parent, "geom", type=kind, pos=vector(pos), size=vector(size),
                         material=material, contype="0", conaffinity="0", mass="0",
                         **attributes)


def panel(parent, pos, size, material, **attrs):
    return detail(parent, "box", pos, size, material, **attrs)


def disc(parent, pos, radius, height, material):
    return detail(parent, "cylinder", pos, (radius, height), material)


def line(parent, a, b, radius, material, **attrs):
    return ET.SubElement(parent, "geom", type="capsule", fromto=vector([*a, *b]),
                         size=str(radius), material=material, contype="0", conaffinity="0",
                         mass="0", **attrs)


def paint(geom, material):
    geom.attrib.pop("rgba", None)
    geom.set("material", material)


def rounded(assets, name, half_size, radius):
    """Supply a beveled convex hull for one camera-only shape."""
    verts = []
    for side in (-1, 1):
        for front in (-1, 1):
            for top in (-1, 1):
                for i in range(5):
                    angle = i * math.pi / 8
                    for j in range(5):
                        slope = j * math.pi / 8
                        normal = (math.cos(angle)*math.cos(slope),
                                  math.sin(angle)*math.cos(slope), math.sin(slope))
                        for sign, size, n in zip((side,front,top), half_size, normal):
                            verts.append(sign*(size-radius+radius*n))
    ET.SubElement(assets, "mesh", name=name, vertex=vector(verts))


def surfaces(root):
    assets = ET.SubElement(root, "asset")
    rounded(assets, "fish_piece", (.022, .024, .018), .003)
    rounded(assets, "plate", (.045, .045, .008), .003)
    data = {}
    for name, key, repeat in (("maple", "american_walnut_veneer", "0.55 0.55"),
                              ("slate", "granite_tile", "0.75 0.75"),
                              ("counter", "wood_table_001", "1 1")):
        fname = key + ".png"
        data[fname] = (Path(__file__).parent / "textures" / fname).read_bytes()
        ET.SubElement(assets, "texture", type="2d", name=key, file=fname)
        ET.SubElement(assets, "material", name=name, texture=key, texrepeat=repeat,
                      specular=".17", shininess=".32")
    for name, colour, shine in [
        ("steel", ".56 .64 .69", ".94"), ("dark", ".055 .081 .092", ".22"),
        ("lacquer", ".035 .21 .24", ".36"), ("ceramic", ".70 .79 .78", ".26"),
        ("blue", ".031 .184 .30", ".28"), ("pale", ".99 .80 .57", ".19"),
        ("nori", ".09 .15 .08", ".11"), ("herb", ".14 .47 .13", ".08"),
        ("stem", ".37 .61 .14", ".13"), ("soya", ".105 .038 .016", ".71"),
        ("tomato", ".82 .09 .032", ".31"), ("gold", ".83 .48 .14", ".57"),
        ("amber", ".75 .25 .04", ".22"), ("lemon", ".89 .65 .042", ".22"),
        ("mint", ".25 .74 .61", ".35"), ("fish", ".91 .26 .12", ".37"),
        ("cream", ".98 .90 .76", ".12"),
    ]:
        ET.SubElement(assets, "material", name=name, rgba=colour+" 1", specular=shine,
                      shininess=".43")
    return data


def boards(world):
    # Grain, cutting board finger holes, inlaid trim and glazed rims.
    for site in world.findall("site"):
        world.remove(site)
    for geom in list(world.findall("geom")):
        name = geom.get("name", "")
        x, y, _ = map(float, geom.get("pos").split())
        if name.startswith("board"):
            paint(geom, "maple")
            disc(world, (x-.034, y+.035, .00015), .0038, .0002, "dark")
            for sign in (-1, 1):
                line(world, (x-.037, y+.041*sign, 0), (x+.037, y+.041*sign, 0), .0006, "counter")
            # Faint marks on the visible margin of each cutting board.
            for j in range(6):
                a = x + .025 + .0015*j
                line(world, (a, y-.017, .0001), (a+.005, y+.009, .0001), .00013, "counter")
        elif name.startswith("dish"):
            paint(geom, "ceramic")
            geom.set("type", "mesh")
            geom.set("mesh", "plate")
            for sign in (-1, 1):
                for a in (.035, .041):
                    line(world, (x-a, y+sign*a, .0001), (x+a, y+sign*a, .0001), .00055, "blue")
                    line(world, (x+sign*a, y-a, .0001), (x+sign*a, y+a, .0001), .00055, "blue")
            for dx, dy in ((-.033, .033), (.033, -.033)):
                for n in range(5):
                    angle = math.tau*n/5
                    disc(world, (x+dx+.003*math.cos(angle), y+dy+.003*math.sin(angle),
                                 .0003), .0018, .0002, "blue")
        elif geom.get("size") == ".306 .257 .022":
            paint(geom, "slate")
        elif geom.get("size") == ".301 .004 .001":
            paint(geom, "steel")
    for body in world.findall("body"):
        name = body.get("name", "")
        if not name.startswith("portion"):
            continue
        i = int(name[-1])
        paint(body.find("geom"), "fish")
        body.find("geom").set("type", "mesh")
        body.find("geom").set("mesh", "fish_piece")
        for j in range(6):
            y = -.020 + j*.007
            # Pale fat lines on the top and front of a salmon portion.
            center = math.sin(1.7*j+i)*.003
            line(body, (-.020, y+.004+math.sin(j*1.9)*.0015, .018), (center, y-.001, .018), .00068, "pale")
            line(body, (center, y-.001, .018), (.020, y+.005+math.cos(j*1.4)*.0013, .018), .00068, "pale")
            line(body, (-.019+j*.006, -.024, .015),
                 (-.013+j*.006, -.024, -.014), .00050, "pale")
        for j in range(3):
            y = (j-1)*.012
            line(body, (-.021, y, .0186), (.021, y, .0186), .00085, "soya",
                 name=f"notch{i}_{j}", rgba=".19 .06 .02 0")


def machinery(world):
    # Bearing housings, a guide track, belt slots and fasteners for the gantries.
    for prefix, sign in (("a", 1), ("b", -1)):
        beam = world.find(f".//body[@name='{prefix}_beam']")
        carriage = world.find(f".//body[@name='{prefix}_sled']")
        tool = world.find(f".//body[@name='{prefix}_tool']")
        y = sign*.030
        paint(beam.find("geom"), "steel")
        paint(carriage.find("geom"), "dark")
        paint(tool.find("geom"), "steel")
        for d in (-1, 1):
            line(beam, (-.28, y+d*.0045, .222), (.28, y+d*.0045, .222), .0013, "dark")
            panel(beam, (d*.286, y, .218), (.012, .016, .013), "lacquer")
            disc(beam, (d*.286, y, .232), .004, .001, "steel")
            for e in (-1, 1):
                disc(carriage, (.019*d, sign*.014 + e*.014, .233), .0023, .001, "steel")
        panel(carriage, (0, sign*.026, .233), (.011,.005,.001), "mint" if sign == 1 else "gold")
        disc(tool, (0,0,.070), .015, .006, "dark")
        disc(tool, (0,0,.077), .013, .002, "steel")
        if prefix == "a":
            paint(tool.find("geom[@name='press']"), "steel")
        else:
            paint(tool.find("geom[@name='palm']"), "amber")
            for d in (-1, 1):
                line(tool, (d*.016,-.020,.042), (d*.035,-.020,.042), .0013, "dark")


def mise_en_place(world):
    # Counter surrounds the reachable area. None of these props lie inside the stroke.
    panel(world, (0,0,-.061), (.74,.49,.022), "counter")
    panel(world, (0,.46,.135), (.67,.02,.188), "lacquer")
    panel(world, (0,.423,.122), (.58,.033,.010), "maple")
    for side in (-1,1):
        panel(world, (side*.307,0,-.026), (.002,.258,.014), "steel")
        panel(world, (side*.391,.007,-.027), (.067,.222,.011), "counter")
    # Diffusers beside the pass and above the back shelf.
    for side in (-1,1):
        panel(world,(side*.46,0,.008),(.006,.22,.022),"steel")
        panel(world,(side*.454,0,.014),(.002,.212,.010),"cream")
    panel(world,(0,.39,.129),(.46,.006,.003),"cream")
    # Glazed condiment cups with sesame, citrus and soy.
    rng = random.Random(12)
    for side in (-1, 1):
        for i, y in enumerate((-.145, -.016, .115)):
            x = side*.39
            disc(world, (x,y,.004), .048, .020, "blue")
            disc(world, (x,y,.025), .048, .002, "ceramic")
            disc(world, (x,y,.027), .043, .001, "soya" if not i else "dark")
            if i == 0:
                for _ in range(14):
                    a, r = rng.random()*math.tau, rng.random()*.034
                    detail(world, "ellipsoid", (x+r*math.cos(a),y+r*math.sin(a),.0285),
                           (.0021,.00095,.0005), "pale", euler=f"0 0 {a*57.296}")
            if i == 1:
                for n in range(7):
                    a = n*math.tau/7
                    at = (x+.027*math.cos(a), y+.027*math.sin(a), .034+.002*(n%2))
                    detail(world, "sphere", at, (.012,), "tomato" if side<0 else "lemon")
                detail(world, "sphere", (x,y,.042), (.016,), "tomato" if side<0 else "lemon")
            if i == 2:
                for n in range(16):
                    a = n*math.tau/16
                    pos = (x+.024*math.sin(a),y+.024*math.cos(a),.04+rng.random()*.035)
                    line(world,(x,y,.027),pos,.0015,"stem")
                    detail(world,"ellipsoid",pos,(.008,.019,.003),
                           "herb" if n%2 else "stem",euler=f"30 0 {n*22.5}")
    # Pair of chopsticks, serving counter and a rack of bottles.
    for n in range(5):
        x = (n-2)*.119
        panel(world,(x,-.308,-.028),(.045,.041,.006),"lacquer")
        for k in (-1,1):
            line(world,(x+k*.006,-.407,-.018),(x+k*.004,-.263,-.018),.0026,"maple")
        bx = (n-2)*.084
        disc(world,(bx,.312,.02),.031,.059,"soya" if n%2 else "lacquer")
        disc(world,(bx,.312,.023),.0315,.022,"cream")
        disc(world,(bx,.312,.08),.017,.022,"dark")
        disc(world,(bx,.312,.105),.017,.005,"gold" if n%2 else "amber")


def camera_model(xml):
    root = ET.fromstring(xml)
    data = surfaces(root)
    world = root.find("worldbody")
    boards(world)
    machinery(world)
    mise_en_place(world)
    head = root.find("visual/headlight")
    head.set("active","0")
    world.remove(world.find("light"))
    # Warm work lamp and a broad, cooler fill at the pass.
    ET.SubElement(world,"light",pos="-.32 -.42 .94",dir=".30 .38 -1",diffuse=".62 .55 .46",
                  specular=".35 .30 .29",cutoff="75",exponent="0",castshadow="true",attenuation="1 0 0")
    ET.SubElement(world,"light",pos=".41 .24 .72",dir="-.38 -.26 -1",diffuse=".28 .35 .40",
                  specular=".20 .23 .26",cutoff="80",exponent="0",castshadow="false",attenuation="1 0 0")
    ET.SubElement(world,"light",pos=".16 -.4 .49",dir="-.1 .42 -1",diffuse=".26 .24 .20",
                  specular="0 0 0",cutoff="88",exponent="0",castshadow="false",attenuation="1 0 0")
    ET.SubElement(world,"light",pos="-.58 -.49 .21",dir=".65 .5 -.18",diffuse=".24 .26 .31",
                  specular=".06 .07 .10",cutoff="89",exponent="0",castshadow="false",attenuation="1 0 0")
    ET.SubElement(world,"light",pos=".61 -.51 .13",dir="-.54 .53 -.05",diffuse=".21 .19 .16",
                  specular=".03 .02 .01",cutoff="89",exponent="0",castshadow="false",attenuation="1 0 0")
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"), assets=data)


def show_frame(model, data, joints, strokes):
    data.qpos[:] = joints
    for i, count in enumerate(strokes):
        for j in range(3):
            model.geom(f"notch{i}_{j}").rgba[3] = float(j < count)
    mj.mj_forward(model,data)
