import numpy as np
from phase1_metrics import profile, concentration

def test_equal_mixture():
    for d in profile([[1,1],[2,2]]):
        assert np.isclose(d["alpha"],2)
        assert np.isclose(d["gamma"],2)
        assert np.isclose(d["beta"],1)

def test_spatial_segregation():
    for d in profile([[1,0],[0,1]]):
        assert np.isclose(d["alpha"],1)
        assert np.isclose(d["gamma"],2)
        assert np.isclose(d["beta"],2)

def test_unequal_weights():
    d=next(d for d in profile([[9,0],[0,1]]) if d["order"]=="2")
    assert np.isclose(d["alpha"],1)
    assert np.isclose(d["gamma"],1/.82)
    assert np.isclose(d["beta"],1/.82)

def test_empty_and_concentration():
    assert profile([[0,0]])==[]
    assert concentration([9,1,0])["n90"]==1
    assert concentration([9,1,0])["n95"]==2

def test_nested_grid():
    from phase1_spatial import aggregate
    h=np.array([[1.,0.],[0.,1.],[2.,0.]])
    z=aggregate(h,np.array([0,0,6]),np.array([0,1,0]),3)
    assert np.allclose(z,[[1,1],[2,0]])
    a=next(d for d in profile(h) if d["order"]=="2")
    b=next(d for d in profile(z) if d["order"]=="2")
    assert b["alpha"]>=a["alpha"]
    assert np.isclose(a["gamma"],b["gamma"])
