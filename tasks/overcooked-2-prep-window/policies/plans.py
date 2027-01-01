"""Reference plans use the same motor routines on every seed."""


def serve(robot, batch):
    for start in range(0, robot.count, batch):
        jobs = range(start, min(start + batch, robot.count))
        for i in jobs:
            robot.prepare(i)
        for i in jobs:
            robot.deliver(i)


def win(robot):
    serve(robot, robot.count)


def lose(robot):
    serve(robot, 1)


def shortcut(robot):
    for i in range(robot.count):
        robot.deliver(i)


def nothing(robot):
    robot.wait(120)
