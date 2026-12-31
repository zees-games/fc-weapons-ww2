"""Clips and stills left off the pages after looking at them, with the reason the page gives."""

GLASSY = "in the build used for filming this launcher renders glassy blue-white in first person, unlike its textures in the side view (its reload also did not start)"
SKIP = {
    ("ww2_panzerschreck", "*"): GLASSY,
    ("ww2_bazooka_m1", "aim"): "aiming does not change the first-person view of this launcher",
    ("ww2_mg42", "aim"): "the stock fills the middle of the screen when aiming in the build used for filming",
    ("ww2_m1_garand", "aim"): "the support hand and sleeve cover the rifle when aiming in the build used for filming",
}


def skipped(wid, name):
    """The reason `name` of `wid` is not shown, or an empty string."""
    return SKIP.get((wid, "*")) or SKIP.get((wid, name), "")
