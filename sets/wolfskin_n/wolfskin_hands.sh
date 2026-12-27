. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# the list of triangles that go (the curls: no part that reaches down the bracer), then the cuff's rows of roots
export PYTHONPATH=$GEAR_WORK/py
python ownfine.py wolfskin hands "where:(sat<22)&(((abs(x)-.521)*-.657+(y-.077)*.151+(z-1.044)*.738)>.188)&(lum<150)&(least((abs(C[:,0])-.521)*-.657+(C[:,1]-.077)*.151+(C[:,2]-1.044)*.738)>.150)" && python cuff.py
