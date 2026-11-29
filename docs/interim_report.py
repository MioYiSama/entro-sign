import typing
from pathlib import Path

import officecli

with officecli.create(
    Path(__file__).parent.joinpath("中期报告.docx"), "--force"
) as doc:
    doc = typing.cast(officecli.Document, doc)
