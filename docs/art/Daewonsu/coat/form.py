"""Dress tunic cut. Centimetres in game rest space, Y up, negative Z forwards."""
import numpy as np

# Height, half width, front, back, section exponent.
KEYS = np.array([
    [61,24.2,-12.2,16.7,2.25],
    [74,23.3,-12.7,16.1,2.25],
    [85,21.6,-13.7,15.6,2.25],
    [93,20.2,-14.6,14.3,2.25],
    [99,18.7,-15.9,12.5,2.2],
    [103,17.7,-16.5,11.5,2.2],
    [107,17.5,-17.0,10.6,2.2],
    [112,17.9,-17.7,10.0,2.2],
    [119,18.9,-18.1,9.5,2.25],
    [125,20.9,-17.8,9.4,2.35],
    [130,22.4,-16.9,9.7,2.5],
    [135,23.6,-15.1,9.9,2.65],
    [139,24.1,-13.7,9.6,2.65],
    [142,23.5,-12.1,8.6,2.55],
    [144,22.7,-10.8,7.4,2.55],
    [145,21.7,-10.2,6.7,2.45],
    [146,18.5,-9.7,6.0,2.4],
    [147,13.6,-9.25,5.4,2.25],
    [148,8.5,-8.9,4.8,2.0],
    [149,7.2,-8.9,4.6,2.0],
])


def section(y):
    return tuple(np.interp(y, KEYS[:, 0], v) for v in KEYS.T[1:])


def tailor(points):
    """Take in the coat and the layers sewn to it in the same rest frame.

    The uncut pattern defines the embroidery and the attachment paths.
    Ease is removed separately at the side seams, chest and centre back.
    Depth offsets stop at the wool, keeping the trim proud of the fabric.
    """
    x, y, z = np.asarray(points, dtype=float).T
    _, front_z, back_z, _ = section(y)
    level = [68, 78, 88, 95, 102, 109, 116, 125, 135, 141, 146, 149]
    side = np.interp(y, level, [.047,.052,.053,.078,.102,.111,.102,.081,.077,.073,.067,.062])
    chest = np.interp(y, level, [.15,.18,.27,.36,.55,.86,1.03,1.08,.84,.54,.24,.12])
    back = np.interp(y, level, [1.5,1.75,1.87,2.12,2.65,2.8,2.18,1.36,1.22,.97,.63,.37])
    t = np.clip((z - front_z) / (back_z - front_z), 0., 1.)
    # Keep the collar seat wide enough for the clavicles and turning neck.
    neck = np.clip((y - 139.)/5., 0., 1.) * np.clip((14. - abs(x))/5., 0., 1.)
    return np.column_stack([x*(1. - side*(1. - neck)), y,
                            z + (chest*(1. - t) - back*t)*(1. - neck)])


def torso(y, theta):
    """Surface at y and angle theta in radians (+X at pi/2)."""
    rx, f, b, n = section(y)
    s, c = np.sin(theta), np.cos(theta)
    r = (abs(s)**n + abs(c)**n)**(-1/n)
    return np.array([rx*s*r, y+theta*0, (f+b)/2-(b-f)*c*r/2])


def front(x, y, back=False):
    rx, f, b, n = section(y)
    return (f+b)/2 + (1 if back else -1)*(b-f)/2*np.maximum(0, 1-abs(x/rx)**n)**(1/n)


def shoulder(x, z):
    """Approximate Y on shoulder slope."""
    low, high = np.asarray(x)*0 + 136, np.asarray(x)*0 + 149
    for _ in range(12):
        y = (low+high)/2
        inside = (front(x,y) <= z) & (z <= front(x,y,True))
        low, high = np.where(inside,y,low), np.where(inside,high,y)
    return (low+high)/2
