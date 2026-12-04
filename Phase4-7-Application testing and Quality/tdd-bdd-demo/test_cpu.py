from cpu import is_high_cpu


def test_normal_cpu():
    assert is_high_cpu(79) is False


def test_boundary_cpu():
    assert is_high_cpu(80) is True


def test_high_cpu():
    assert is_high_cpu(85) is True
