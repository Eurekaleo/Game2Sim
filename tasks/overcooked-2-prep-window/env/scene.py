"""Original geometry in metres. The two carts slide on separate Y runners."""

from env.rules import GOAL


def pair(xy):
    return " ".join(map(str, xy))


def model_xml(scene, dt):
    world = [
        '<light pos="0.3 -0.4 0.85" dir="-0.3 0.5 -1" diffuse=".60 .62 .64" castshadow="false"/>',
        '<camera name="kitchen" pos="0 -0.26 .82" xyaxes="1 0 0 0 .95 .31" fovy="43"/>',
        '<geom type="box" size=".306 .257 .022" pos="0 0 -.038" rgba=".13 .21 .27 1"/>',
        '<geom type="box" size=".301 .004 .001" pos="0 .001 -.015" rgba=".88 .74 .44 1"/>',
        '<geom type="plane" size=".9 .9 .1" pos="0 0 -.37" rgba=".065 .105 .145 1"/>',
    ]
    for i in range(GOAL):
        xy = pair(scene["boards"][i])
        plate = pair(scene["plates"][i])
        world += [
            f'<geom name="board{i}" type="box" size=".044 .045 .008" pos="{xy} -.008" rgba=".80 .59 .36 1"/>',
            f'<geom name="dish{i}" type="box" size=".045 .045 .008" pos="{plate} -.008" rgba=".82 .94 .93 1"/>',
            f'<body name="portion{i}" pos="{xy} .018"><freejoint/>'
            f'<geom name="food{i}" type="box" size=".022 .024 .018" mass=".075" rgba=".9 .28 .13 1"/></body>',
        ]
        bx, by = scene["boards"][i]
        dx, dy = scene["plates"][i]
        for sign in (-1, 1):
            world += [
                f'<site type="box" size=".001 .043 .00015" pos="{bx + sign*.038} {by} 0" rgba=".58 .34 .14 1"/>',
                f'<site type="box" size=".001 .040 .00015" pos="{dx + sign*.039} {dy} 0" rgba=".2 .52 .58 1"/>',
                f'<site type="box" size=".039 .001 .00015" pos="{dx} {dy+sign*.039} 0" rgba=".2 .52 .58 1"/>',
            ]
    for sign in (-1,1):
        world.append(f'<geom type="box" size=".007 .263 .008" pos="{sign*.293} 0 .213" rgba=".27 .34 .39 1"/>')
        for y in (-.24,.24):
            world.append(f'<geom type="box" size=".007 .007 .119" pos="{sign*.293} {y} .088" rgba=".27 .34 .39 1"/>')
    actuators = []
    for prefix, y, colour in (("a", .219, ".16 .65 .65"), ("b", -.219, ".92 .59 .16")):
        # Independent axis slides. Joint refs give the physical coordinates at reset.
        cutter = prefix == "a"
        rail_y = .030 if cutter else -.030
        z = .095
        world += [
            f'<body name="{prefix}_beam" pos="0 {y} 0">'
            f'<joint name="{prefix}y" type="slide" axis="0 1 0" range="-.25 .25" ref="{y}"/>'
            f'<geom type="box" size=".285 .009 .009" pos="0 {rail_y} .213" mass="1.25" rgba="{colour} 1"/>',
            f'<body name="{prefix}_sled">'
            f'<joint name="{prefix}x" type="slide" axis="1 0 0" range="-.25 .25"/>'
            f'<geom type="box" size=".027 .025 .019" pos="0 {rail_y/2} .213" mass=".42" rgba=".20 .25 .30 1"/>',
            f'<body name="{prefix}_tool" pos="0 0 {z}" gravcomp="1">'
            f'<joint name="{prefix}z" type="slide" axis="0 0 1" range=".01 .11" ref="{z}"/>'
            '<geom type="cylinder" pos="0 0 .110" size=".010 .070" mass=".32" rgba=".51 .60 .65 1"/>',
        ]
        if cutter:
            world += [
                '<geom type="box" pos="0 0 .048" size=".023 .02 .017" mass=".31" rgba=".12 .48 .49 1"/>',
                '<geom name="press" type="box" pos="0 0 .016" size=".019 .006 .016" mass=".12" rgba=".80 .84 .90 1"/>',
            ]
        else:
            world += [
                '<camera name="wrist" pos="0 -.082 .079" xyaxes="1 0 0 0 .73 .68" fovy="62"/>',
                '<geom name="palm" type="box" pos="0 0 .047" size=".047 .020 .018" mass=".76" rgba=".88 .46 .08 1"/>',
            ]
            for pad, sign in (("left", -1), ("right", 1)):
                world += [
                    f'<body pos="{sign * .039} 0 0" gravcomp="1">'
                    f'<joint name="{pad}" type="slide" axis="{sign} 0 0" range=".0001 .0425" ref=".033"/>'
                    f'<geom name="{pad}" type="box" size=".006 .016 .022" pos="0 0 .008"'
                    ' friction="1.5 .005 .0001" priority="1" solref=".004 1" mass=".12" rgba=".15 .17 .20 1"/>'
                    '</body>',
                ]
        world.append('</body></body></body>')
        for axis, damping in zip("xyz", (240, 340, 200)):
            actuators.append(f'<position joint="{prefix}{axis}" kp="10000" kv="{damping}" forcerange="-24 24"/>')
    for finger in ("left", "right"):
        actuators.append(f'<position joint="{finger}" kp="6000" kv="50" forcerange="-20 20"/>')
    return f"""
      <mujoco model="service">
        <compiler autolimits="true"/>
        <option timestep="{dt}" integrator="implicitfast" cone="elliptic" impratio="10"/>
        <visual><global offwidth="1280" offheight="800"/><headlight ambient=".37 .37 .37" diffuse=".23 .23 .23"/></visual>
        <default><geom solref=".005 1" friction=".9 .005 .0001"/></default>
        <worldbody>{''.join(world)}</worldbody>
        <equality><joint joint1="left" joint2="right" solref=".005 1"/></equality>
        <actuator>{''.join(actuators)}</actuator>
      </mujoco>"""


def indicate_cuts(model, strokes):
    """Show the same preparation state in the policy camera and in a replay."""
    for i, count in enumerate(strokes):
        model.geom(f"food{i}").rgba[:3] = (.90, .28 + .12 * count, .13 + .085 * count)
