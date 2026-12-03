import table


def test_every_part_fits_one_sheet():
    assert all(r["inside_sheet"] for r in table.fit_report())


def test_leg_slots_interlock():
    a, b = table.leg(True), table.leg(False)
    slot_depth_a = table.H - min(y for x, y in a if 0 < x < table.LEG_W and y > 0)
    slot_depth_b = max(y for x, y in b if 0 < x < table.LEG_W and y < table.H)
    assert abs(slot_depth_a + slot_depth_b - table.H) < 1e-9     # slots meet at mid-height


def test_exports(tmp_path):
    table.svg(tmp_path / "t.svg"); table.dxf(tmp_path / "t.dxf")
    assert (tmp_path / "t.svg").read_text().count("<polygon") == 3
    d = (tmp_path / "t.dxf").read_text()
    assert d.count("LWPOLYLINE") == 3 and d.rstrip().endswith("EOF")


def test_coupon_has_tight_target_loose():
    names = [s["name"] for s in table.coupon()["slots"]]
    assert [n.split("_")[1] for n in names] == ["tight", "target", "loose"]
