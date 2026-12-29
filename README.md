# Scenet CBZ · v1.0.0

把带 pages 的 Scenet 工程导出为 CBZ 漫画。每页一张 PNG，保留文档页序和右读方向。解压后在根目录操作，需 Python 3.12。

An unofficial [Scenet #409](https://github.com/creatoan/scenet/issues/409) companion. The local launcher adds build --cbz for this shell and forwards other commands to Scenet. No upstream files are modified.

## Windows PowerShell

~~~powershell
python -m venv .venv
$env:Path = "$PWD\bin;$PWD\.venv\Scripts;$env:Path"
python -m pip install -r requirements.txt
scenet build --cbz example.scene.yaml -o example.cbz --series Demo --number 01 --language en
python -m unittest -v
~~~

## Linux / macOS

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
chmod +x bin/scenet
export PATH="$PWD/bin:$PATH"
scenet build --cbz example.scene.yaml -o example.cbz --series Demo --number 01 --language en
python -m unittest -v
~~~

也可直接运行 / Direct invocation

~~~sh
python scenet_cbz.py build --cbz example.scene.yaml -o second.cbz
~~~

## 输出与限制 / Output and limits

- 必须在源文件定义页面。每个页面单位对应一个像素，尺寸四舍五入，单页最多 3200 万像素。示例是两页 800×1200 的模拟工程。只使用可信文件，不覆盖已有输出。
- Every page becomes a numbered PNG at one pixel per page unit, rounded to integer dimensions. The archive preserves page order. Right-to-left uses Manga=YesAndRightToLeft, without reversing filenames. Existing destinations are refused. Discard any partial output after a disk write error.
- 标题与创作者读取自 meta.title 和 meta.creators。作者角色使用 writer、author、artist、penciller、inker、colorist、letterer、cover artist 或 editor，缺失或未知角色会提示并跳过。系列、期号、语言需用参数传入。
- Scenet 0.17.0 lacks native series, number and language in its validated metadata. Use --series, --number and --language (lowercase two- or three-letter code). Artist maps to Penciller. Review names before distribution. Only the options shown above are available for CBZ. Keep the same runtime, inputs and dependencies for reproducible output. resvg-py is required only for this add-on.

## 验证 / Verification

v1.0.0 首版。测试页序、PNG 尺寸、元数据、重复构建、防覆盖及无分页输入。另用官方 XSD 校验 XML，上游双页样例逐页核对像素。未在阅读器中手工测试。

Targets [Anansi ComicInfo 2.0](https://anansi-project.github.io/docs/comicinfo/schemas/v2.0). Independently checked the [official XSD](https://github.com/anansi-project/comicinfo/blob/main/schema/v2.0/ComicInfo.xsd) and upstream [gallery](https://github.com/creatoan/scenet/tree/main/examples/gallery) examples 36 and 48 on Windows. For manual review, open example.cbz in Komga and YACReader and check that the day page precedes night and paging proceeds right to left. Reader preferences may override metadata.

MIT. Scenet and resvg-py are installed separately under their respective licenses. No upstream examples or fonts are bundled.
