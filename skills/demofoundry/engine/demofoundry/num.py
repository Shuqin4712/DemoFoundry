"""Numbers as they are written into a page."""


def R3(v, digits=3):
    """``v`` rounded, never ``-0.0``: the sign of a rounding residue differs between platforms,
    and the generated files must not."""
    r = round(v, digits)
    return r if r else abs(r)
