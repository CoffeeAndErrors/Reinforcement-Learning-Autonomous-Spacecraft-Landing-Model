# ─────────────────────────────────────────────────────
# render/utils/color_palette.py — Centralized color definitions
# ─────────────────────────────────────────────────────

class Colors:
    """Professional color palette for lunar lander rendering."""

    # ── Background ──
    SPACE_BLACK       = (5, 5, 15)
    SPACE_DEEP        = (8, 8, 24)
    STAR_WHITE        = (240, 240, 255)
    STAR_DIM          = (140, 140, 170)
    STAR_WARM         = (255, 220, 180)
    STAR_BLUE         = (180, 200, 255)

    # ── Moon surface ──
    MOON_LIGHT        = (180, 175, 165)
    MOON_MID          = (140, 135, 125)
    MOON_DARK         = (100, 95, 88)
    MOON_SHADOW       = (60, 58, 52)
    CRATER_INNER      = (90, 85, 78)
    CRATER_RIM        = (160, 155, 145)

    # ── Landing pad ──
    PAD_BASE          = (90, 90, 100)
    PAD_STRIPE        = (220, 60, 60)
    PAD_LIGHT_ON      = (80, 255, 120)
    PAD_LIGHT_OFF     = (30, 80, 40)
    PAD_GLOW          = (80, 255, 120, 40)

    # ── Lander ──
    HULL_LIGHT        = (210, 215, 225)
    HULL_MID          = (170, 175, 185)
    HULL_DARK         = (120, 125, 135)
    HULL_ACCENT       = (60, 140, 220)
    WINDOW_GLASS      = (100, 200, 255)
    WINDOW_REFLECT    = (180, 230, 255)
    LEG_COLOR         = (150, 150, 160)
    LEG_PAD           = (200, 200, 210)

    # ── Engine / flame ──
    FLAME_CORE        = (255, 255, 240)
    FLAME_INNER       = (255, 200, 60)
    FLAME_MID         = (255, 120, 20)
    FLAME_OUTER       = (255, 60, 10)
    FLAME_TIP         = (180, 30, 5)
    EXHAUST_HOT       = (255, 180, 80)
    EXHAUST_WARM      = (200, 140, 60)
    EXHAUST_COOL      = (120, 100, 80)
    EXHAUST_FAINT     = (80, 70, 60)

    # ── Effects ──
    EXPLOSION_CORE    = (255, 255, 200)
    EXPLOSION_FIRE    = (255, 160, 40)
    EXPLOSION_SMOKE   = (100, 90, 80)
    EXPLOSION_EMBER   = (255, 100, 20)
    LANDING_GLOW      = (100, 255, 150, 60)
    SCREEN_SHAKE_TINT = (255, 80, 40, 30)

    # ── UI / HUD ──
    HUD_TEXT          = (200, 210, 220)
    HUD_VALUE         = (255, 255, 255)
    HUD_WARN          = (255, 200, 60)
    HUD_DANGER        = (255, 80, 60)
    HUD_SUCCESS       = (80, 255, 120)
    HUD_BG            = (15, 15, 30, 160)
    HUD_BORDER        = (60, 65, 80)
    FUEL_BAR_FULL     = (80, 220, 120)
    FUEL_BAR_MID      = (220, 200, 60)
    FUEL_BAR_LOW      = (255, 70, 50)
    FUEL_BAR_BG       = (40, 40, 50)

    # ── Shadow ──
    SHADOW_COLOR      = (30, 28, 25, 80)
