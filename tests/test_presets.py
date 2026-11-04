"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, und jedes Preset zeigt den Effekt, den sein Hilfetext verspricht."""

import smg_constants as C
import smg_evaluation as ev
import smg_presets as P


def _settings(name):
    return ev.Settings(**C.PRESETS[name])


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_bounds_and_choices():
    for preset in C.PRESETS.values():
        assert C.N_MIN <= preset["n"] <= C.N_MAX and 0 <= preset["seed"] <= C.SEED_MAX
        assert C.REACH_MIN <= preset["reach"] <= C.REACH_MAX and preset["reach"] % 2 == 0 and preset["cons"] in C.CONSTRAINTS and C.K_MIN <= preset["k"] <= C.K_MAX


def test_default_preset_equals_the_default_settings():
    assert ev.Settings(**C.PRESETS["Standardfall (Voreinstellung)"]) == ev.Settings()
    d = ev.Settings()
    assert [P.SETTING_SPECS[key].default for key in ("n_slider", "seed_input", "reach_slider", "cons_select", "k_slider")] == [d.n, d.seed, d.reach, d.cons, d.k]


def test_setting_specs_cover_every_preset_key_and_have_valid_defaults():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    for spec in P.SETTING_SPECS.values():
        assert spec.choices is None or (spec.default in spec.choices and spec.lo in spec.choices and spec.hi in spec.choices)


def test_no_single_regler_change_of_the_default_lands_on_another_preset():
    """Das Layout setzt jeden Regler auf seinen Höchstwert (oder Tiefstwert): das darf kein Preset treffen, sonst bliebe ein Preset markiert."""
    default = dict(C.PRESETS["Standardfall (Voreinstellung)"])
    for state_key, spec in P.SETTING_SPECS.items():
        key = next(k for k, v in P.PRESET_KEYS.items() if v == state_key)
        for value in (spec.hi, spec.lo):
            if value == default[key]:
                continue                                  # das Layout setzt dann den anderen Wert
            variant = {**default, key: value}
            assert all(variant != preset for preset in C.PRESETS.values()), (state_key, value)


def test_preset_numbers_in_the_help_texts_hold():
    expected = {"Standardfall (Voreinstellung)": (14, 20), "Kardinalität": (17, 19), "Wald": (21, 22), "Große Reichweite": (28, 30), "Kleiner Plan": (12, 17)}
    for name, (greedy, opt) in expected.items():
        v = ev.run_view(_settings(name))
        assert (v["greedy"], v["opt"]) == (greedy, opt), name
        assert f"{greedy}" in C.PRESET_HELP[name] and f"{opt}" in C.PRESET_HELP[name], name


def test_default_has_a_gap_and_the_bound_is_exact_there():
    v = ev.run_view(_settings("Standardfall (Voreinstellung)"))
    assert v["greedy"] < v["opt"] and v["bound"]["bound"] == v["opt"]


def test_card_preset_has_the_cardinality_guarantee_and_the_others_one_half():
    assert round(ev.run_view(_settings("Kardinalität"))["guarantee"], 4) == 0.7037
    for name in ("Standardfall (Voreinstellung)", "Wald", "Große Reichweite", "Kleiner Plan"):
        assert ev.run_view(_settings(name))["guarantee"] == 0.5
