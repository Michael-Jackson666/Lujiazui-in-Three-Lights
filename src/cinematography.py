from studio import *


def view(key, t):
    mood = os.getenv("LIGHT", "sunset")
    u = (t * 95 + 0.5) / 96
    t = t - 0.5
    if key == 4 and mood == "sunset":
        return (344 - 44 * t, 126 + 118 * t, 601 + 29 * t), (0, 0, 558 + 65 * t), 33 + 5 * t
    if key == 5:
        if mood == "cloud":
            t = (u - 1) * 0.69
        elif mood == "sunset":
            t = u * 0.68
        elif mood == "violet":
            t = 0.4 - u * 0.74
        if mood == "sunset":
            return (350 - 58 * t, -36 + 66 * t, 486 - 8 * t), (171, 108, 450 - 6 * t), 40 + 4 * t
        return (350 - 16 * t, -36 + 55 * t, 486 + 3 * t), (171, 108, 450), 40 + 2 * t
    if key == 6 and mood in ("cloud", "violet"):
        t = t if mood == "violet" else -t
        return (
            (-1392 + 20 * t, 443 + 27 * t, 12 + 4 * t),
            (-25, 405 + 4 * t, 12 + 4 * t),
            21.45 - 1.35 * t,
        )
    if key == 7 and mood in ("sunset", "violet"):
        t = (u - 1) * 0.83 if mood == "sunset" else u * 0.83
        return (-1048 + 19 * t, 171 + 126 * t, 411 - 36 * t), (16, 98, 338), 30 - 2 * t
    if key == 10:
        if mood == "cloud":
            return (-1184, 331 - 36 * t, 18 + 3 * t), (-1460, 315 - 14 * t, 34), 44 + 2 * t
        if mood == "sunset":
            return (-1174 - 12 * t, 235 + 28 * t, 21 + 4 * t), (-1460, 305 + 14 * t, 36), 42
        if mood == "violet":
            return (-1173 - 7 * t, 375 + 41 * t, 26 - 5 * t), (-1460, 321 + 19 * t, 36), 47 - 3 * t
    if key == 1:
        return (-1423, 430 + 55 * t, 70 + 8 * t), (-30, 400, 70 + 8 * t), 22.8
    if key == 2:
        return (
            (61 + 4 * t, 96 + 5 * t, 32 + 10 * t),
            Quaternion((0, 0, 1), radians(17 - 13 * t)) @ Quaternion((0, 1, 0), pi),
            17,
        )
    if key == 3:
        return (784 - 61 * t, 102 + 145 * t, 476 + 36 * t), (25, 115, 363), 20
    if key == 4:
        return (345 - 22 * t, 141 + 99 * t, 587 + 36 * t), (0, 0, 490), 36
    if key == 6:
        return (-1392, 443 + 17 * t, 12 + 3 * t), (-25, 405 + 4 * t, 12 + 3 * t), 21.45
    if key == 7:
        return (-1048 + 14 * t, 171 + 118 * t, 411 + 16 * t), (16, 98, 338), 30
    if key == 8:
        return (993 + 8 * t, 77 + 87 * t, 525 - 25 * t), (44, 180, 311), 26
    if key == 9:
        return (-1097 + 43 * t, 1575 + 35 * t, 185 + 16 * t), (-145, 338, 230), 35
    if key == 10:
        return (-1184, 328 + 28 * t, 17 + t), (-1460, 311 + 13 * t, 33), 45


def cameras(cam):
    from story import ANGLES

    for i in range(1, 11):
        cam("%02d  /  " % i + ANGLES[i - 1], 1 + (i - 1) * 96, i * 96, lambda t: view(i, t))
    S.frame_end = 960
    S.frame_set(int(os.getenv("START", "48")))
