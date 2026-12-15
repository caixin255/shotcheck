# Field note 01 · 混合尺寸的分镜交付

一次内部试用，样本来自同一批已选分镜。目标是判断能否统一要求横版尺寸，
以及是否有打不开的文件、相同像素的图片或明显的九宫格空白。

| 观察项 | 结果 |
| --- | ---: |
| PNG 文件 | 28 |
| 不同像素尺寸 | 7 |
| 纵向 / 横向 | 17 / 11 |
| 首帧无法解码 | 0 |
| 相同 RGBA 像素组 | 0 |
| 等分九宫格纯色或透明格提示 | 0 |

**交付判断**　先按用途区分横竖版，再使用尺寸限制。若直接要求全部为 1536×1024，
只有 8 张符合，其余 20 张会被列为待复核。尺寸不同并不能说明画面有问题。

**验证边界**　这次清单从现有目录生成，无法独立证明应交镜头齐全。
九宫格仅做等分初筛，有边框的空格可能漏检。未进行语义判断或外部用户验证。
原始图片和报告留在本机。

## Repeating the check

Run the following on your own boards with an independently prepared shot list.
Use the first pass to review sizes before adding any delivery constraints.

```sh
python3 shotcheck.py ./boards shots.txt --grid --html first-pass.html
```

In this internal trial, 28 PNG files had seven sizes. Only eight matched 1536×1024.
Check orientation and delivery requirements before treating a size mismatch as a defect.
