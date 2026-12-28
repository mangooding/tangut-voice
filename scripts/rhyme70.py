"""Compare annotations on the D manuscript, not the sounds themselves."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# Manual circle centres in the left reproductions. Page origins at top left.
MARKS = [[295,142,242,687],[355,145,283,686],[159,209,150,734],
         [226,208,201,733],[286,209,244,732],[156,250,149,764],
         [226,247,201,761],[156,293,149,791],[224,290,199,790],
         [283,292,243,792],[257,373,211,850]]
BOXES = [[333,272,371,306],[278,792,310,824]]


def analysis(marks, boxes):
    pts = np.array(marks,float)
    x,y = np.column_stack((pts[:,:2],np.ones(len(pts)))),pts[:,2:]
    def fit(keep):
        return np.linalg.lstsq(x[keep],y[keep],rcond=None)[0]
    errors = [np.linalg.norm(x[i]@fit(np.arange(len(x))!=i)-y[i]) for i in range(len(x))]
    matrix = fit(slice(None))
    inv = np.linalg.inv(np.vstack((matrix.T,[0,0,1])))[:2]
    a,b = np.array(boxes).reshape(2,2,2)
    first = np.r_[a.mean(axis=0),1]@matrix
    second = inv@np.r_[b.mean(axis=0),1]
    gap = float(np.linalg.norm(first-b.mean(axis=0)))
    def outside(p,box):
        return bool(np.any((p<box[0]-3)|(p>box[1]+3)))
    apart = [outside(first,b), outside(second,a)]
    return dict(matrix=matrix.round(6).tolist(),errors_px=np.round(errors,3).tolist(),
                first_to_second=first.round(2).tolist(),second_to_first=second.round(2).tolist(),
                distance_px=round(gap,3),outside=apart,
                passed=bool(len(x)>=8 and max(errors)<=6 and gap>3*max(errors) and all(apart)))


def main():
    sources = json.loads((ROOT/"reports/recovery.json").read_bytes())["inputs"]
    for name in ["n5217.pdf","n5286.pdf"]:
        if sha256((ROOT/"private"/name).read_bytes()).hexdigest()!=sources[name][1]:
            raise ValueError(name)
    control = analysis(MARKS,[BOXES[0],[266,774,298,806]])
    result = analysis(MARKS,BOXES)
    record = dict(pages={"n5217.pdf":38,"n5286.pdf":7},long_side_px=1160,
                  anchors=MARKS,boxes=BOXES,control_box=[266,774,298,806],
                  plan=sha256((ROOT/"docs/fourth-plan.md").read_bytes()).hexdigest(),
                  script=sha256(Path(__file__).read_bytes()).hexdigest(),
                  numpy=np.__version__,result=result,control=control)
    if control["passed"]:
        raise ValueError("False separation")
    (ROOT/"reports/rhyme70.json").write_bytes((json.dumps(record,indent=2)+"\n").encode())
    print(result)


if __name__=="__main__":
    main()
