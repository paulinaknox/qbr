"""Data models for Quarterly Business Review presentations."""

from __future__ import annotations

from pydantic import BaseModel


class FinancialMetrics(BaseModel):
    revenue: float
    revenue_target: float
    costs: float
    gross_margin: float
    net_income: float
    revenue_growth_pct: float


class KPI(BaseModel):
    name: str
    actual: float
    target: float
    unit: str = ""


class Goal(BaseModel):
    title: str
    description: str


class QBRData(BaseModel):
    company_name: str
    quarter: str  # e.g. "Q1"
    year: int
    presenter: str = ""
    date: str = ""

    executive_summary: str

    financials: FinancialMetrics
    kpis: list[KPI]

    highlights: list[str]
    challenges: list[str]
    next_quarter_goals: list[Goal]
