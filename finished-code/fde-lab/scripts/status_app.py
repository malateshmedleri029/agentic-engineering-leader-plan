import html
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from fde_lab.marketplace import Market

app = FastAPI(title="Repair market")
market = Market(Path("data/market"))
LAB_LOGINS = {"carrier": "lab-carrier", "Ash": "lab-ash", "Birch": "lab-birch", "Cedar": "lab-cedar"}  # for this lab only


def company(given: Annotated[HTTPBasicCredentials, Depends(HTTPBasic())]) -> str:
    if LAB_LOGINS.get(given.username) != given.password:
        raise HTTPException(401, "unknown company", {"WWW-Authenticate": "Basic"})
    return given.username


@app.get("/", response_class=HTMLResponse)
def page(who: Annotated[str, Depends(company)]) -> str:
    rows = market.seen_by(who)
    head = "".join(f"<th>{html.escape(k)}</th>" for k in (rows[0] if rows else {"nothing yet": 0}))
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str('' if v is None else v))}</td>" for v in row.values()) + "</tr>" for row in rows)
    return (f"<!doctype html><title>{html.escape(who)}</title><style>body{{font:16px/1.5 system-ui;margin:40px}}td,th{{text-align:left;"
            f"padding:6px 18px 6px 0;border-bottom:1px solid #ddd}}</style><h1>Repair jobs for {html.escape(who)}</h1><table><tr>{head}</tr>{body}</table>")
