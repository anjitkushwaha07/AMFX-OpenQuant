"""Portable HTML report with escaped user data."""
from html import escape
from .engine import metrics

def html_report(trades, capital=10000):
    m=metrics(trades,capital)
    fields=['entry_time','exit_time','signal','reason','pnl','r','equity']
    row=lambda xs:'<tr>'+''.join('<td>'+escape(str(x))+'</td>' for x in xs)+'</tr>'
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>OpenQuant report</title><style>body{font:16px system-ui;margin:3rem}td{padding:.5rem;border-bottom:1px solid #ccc}</style><h1>Research results</h1><p>Simulation only; not live performance.</p><table>'+''.join(row([k,v]) for k,v in m.items())+'</table><h2>Trades</h2><table>'+row(fields)+''.join(row([t.get(k,'') for k in fields]) for t in trades)+'</table></html>'
