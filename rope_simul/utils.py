from . import config

def meter2pix(pos):
    '''
    Converts meter coordinates to pixel coordinates for display.

    Maps 2D positions from a meter-based reference frame (where x=0 is centered
    and y=0 is at the bottom) to pixel coordinates (where (0,0) is top-left,
    x moves right, and y moves down). Handles both a single 2D point [x, y] and 
    a flattened array of multiple points [x1, y1, x2, y2, ...].

    Args:
        pos (list or tuple): A 1D sequence of coordinates in meters.
            Even indices (0, 2, ...) are x-values, odd indices (1, 3, ...) are y-values.

    Globals/Config Used:
        config.Ox (float/int): X-axis origin offset in pixels.
        config.ch (float/int): Canvas height in pixels.
        config.scale (float/int): Scale factor (pixels per meter).

    Returns:
        list: Converted pixel coordinates in the same sequence order as input.
    '''
    Ox, ch, scale = config.Ox, config.ch, config.scale
    CanvPos = []
    for i, xy in enumerate(pos):
        CanvPos.append(Ox + scale * xy if i % 2 == 0 else ch - scale * xy)
    return CanvPos


def circ(pos, rad):
    cx, cy = meter2pix(pos)
    return [cx + rad, cy + rad, cx - rad, cy - rad]
