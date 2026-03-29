"""ChemGuard global application state."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

import httpx
import reflex as rx
from dotenv import load_dotenv


def _load_local_env() -> None:
    """Load frontend env files when running Reflex from the frontend directory."""
    state_dir = Path(__file__).resolve().parent
    frontend_dir = state_dir.parent
    repo_root = frontend_dir.parent

    for env_path in (
        frontend_dir / ".env",
        state_dir / ".env",
        repo_root / ".env",
    ):
        if env_path.exists():
            load_dotenv(env_path, override=False)


_load_local_env()


def _normalize_api_url(raw_url: str) -> str:
    """Prefer IPv4 loopback for local FastAPI calls from the Reflex backend."""
    parsed = urlsplit(raw_url.strip())
    if parsed.hostname != "localhost":
        return raw_url.rstrip("/")

    netloc = "127.0.0.1"
    if parsed.port is not None:
        netloc = f"{netloc}:{parsed.port}"
    if parsed.username:
        auth = parsed.username
        if parsed.password:
            auth = f"{auth}:{parsed.password}"
        netloc = f"{auth}@{netloc}"

    return urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment)).rstrip("/")


API_URL = _normalize_api_url(os.getenv("API_URL", "http://127.0.0.1:8000"))
BACKEND_UNREACHABLE_MESSAGE = f"Cannot reach the backend at {API_URL}."


def _error_message_from_response(response: httpx.Response, fallback: str) -> str:
    """Pull a user-facing error message from a backend response when possible."""
    try:
        payload = response.json()
    except Exception:
        return fallback

    if isinstance(payload, dict):
        detail = payload.get("detail")
        if isinstance(detail, str) and detail.strip():
            return detail.strip()
    return fallback


def _parse_batch_text(raw_text: str) -> list[str]:
    """Accept newline, comma, or whitespace separated SMILES."""
    normalized = raw_text.replace(",", "\n").replace("\t", "\n")
    return [line.strip() for line in normalized.splitlines() if line.strip()]


class BreakdownItem(rx.Base):
    property: str = ""
    display_name: str = ""
    dataset_name: str = ""
    score: float = 0.0
    raw: float = 0.0
    desirability: float = 0.0
    score_pct_text: str = ""
    desirability_pct_text: str = ""
    raw_text: str = ""
    interpretation: str = ""


class StructuralAlertItem(rx.Base):
    name: str = ""
    risk_type: str = ""
    severity: str = ""
    explanation: str = ""
    linked_endpoints_text: str = ""


class BatchResultItem(rx.Base):
    id: str = ""
    smiles: str = ""
    health_score: float = 0.0
    model_used: str = ""
    cached: bool = False


class HistoryItem(rx.Base):
    id: str = ""
    smiles: str = ""
    health_score: float = 0.0
    toxicity_score: float = 0.0
    model_used: str = ""
    created_at: str = ""


RISK_DRIVER_LABELS = {
    "dili": "DILI",
    "herg": "hERG",
    "clintox": "ClinTox",
    "cyp3a4": "CYP3A4",
    "solubility": "Solubility",
    "lipophilicity": "Lipophilicity",
}

RISK_TYPE_LABELS = {
    "dili": "Liver Toxicity",
    "herg": "Cardiac Toxicity",
    "clintox": "Clinical Toxicity",
    "cyp3a4": "Metabolic Interaction",
    "solubility": "Developability Risk",
    "lipophilicity": "Distribution / Liability Risk",
}

PROPERTY_METADATA = {
    "pampa": {
        "display_name": "Passive Membrane Permeability",
        "dataset_name": "PAMPA_NCATS",
    },
    "bbb": {
        "display_name": "Blood-Brain Barrier Penetration",
        "dataset_name": "BBB_Martins",
    },
    "cyp3a4": {
        "display_name": "CYP3A4 Inhibition",
        "dataset_name": "CYP3A4_Veith",
    },
    "herg": {
        "display_name": "hERG Cardiotoxicity Risk",
        "dataset_name": "hERG",
    },
    "dili": {
        "display_name": "Drug-Induced Liver Injury",
        "dataset_name": "DILI",
    },
    "clintox": {
        "display_name": "Clinical Toxicity",
        "dataset_name": "ClinTox",
    },
    "solubility": {
        "display_name": "Water Solubility",
        "dataset_name": "ESOL / AqSolDB type",
    },
    "lipophilicity": {
        "display_name": "Lipophilicity",
        "dataset_name": "Lipo / logP",
    },
}


def _interpret_desirability(property_name: str, desirability: float) -> str:
    if property_name == "pampa":
        if desirability >= 0.7:
            return "Suggests strong passive membrane permeability and better absorption potential."
        if desirability >= 0.4:
            return "Suggests moderate passive permeability with possible absorption limitations."
        return "Suggests weak passive permeability that may reduce oral bioavailability."

    if property_name == "bbb":
        if desirability >= 0.7:
            return "Suggests the molecule can readily cross into the brain, which is useful for CNS drugs but may increase off-target CNS exposure."
        if desirability >= 0.4:
            return "Suggests partial BBB penetration, with context-dependent value depending on whether CNS exposure is desired."
        return "Suggests limited brain penetration, which is often preferred for non-CNS drugs."

    if property_name == "cyp3a4":
        if desirability >= 0.7:
            return "Suggests lower CYP3A4 inhibition liability and a lower risk of drug-drug interactions."
        if desirability >= 0.4:
            return "Suggests a moderate CYP3A4 interaction liability that may need follow-up metabolism testing."
        return "Suggests meaningful CYP3A4 inhibition risk and potential drug-drug interaction concerns."

    if property_name == "herg":
        if desirability >= 0.7:
            return "Suggests lower hERG inhibition risk and a more favorable early cardiac safety profile."
        if desirability >= 0.4:
            return "Suggests an intermediate hERG liability that may warrant targeted electrophysiology follow-up."
        return "Suggests elevated hERG inhibition liability and potential arrhythmia risk."

    if property_name == "dili":
        if desirability >= 0.7:
            return "Suggests lower predicted liver injury risk in early screening."
        if desirability >= 0.4:
            return "Suggests a moderate liver safety liability that may need additional hepatotoxicity follow-up."
        return "Suggests elevated liver toxicity risk, a major cause of late-stage attrition."

    if property_name == "clintox":
        if desirability >= 0.7:
            return "Suggests a lower likelihood of broad clinical toxicity failure signals."
        if desirability >= 0.4:
            return "Suggests mixed overall toxicity signals that may need broader safety follow-up."
        return "Suggests stronger real-world toxicity liability based on clinical toxicity patterns."

    if property_name == "solubility":
        if desirability >= 0.7:
            return "Suggests favorable aqueous solubility that should better support dissolution and exposure."
        if desirability >= 0.4:
            return "Suggests workable solubility, though formulation or exposure constraints may still appear."
        return "Suggests poor aqueous solubility that can limit absorption and effective exposure."

    if property_name == "lipophilicity":
        if desirability >= 0.7:
            return "Suggests lipophilicity is in a favorable range for balancing permeability and developability."
        if desirability >= 0.4:
            return "Suggests lipophilicity is borderline and may need optimization depending on the project profile."
        return "Suggests lipophilicity is outside the preferred range and may hurt permeability or increase liabilities."

    return "Desirability summarizes how favorable this endpoint is for early drug screening."


class AppState(rx.State):
    """Single source of truth for the ChemGuard frontend."""

    smiles_input: str = ""
    model_selected: str = "auto"
    result: dict[str, Any] = {}
    loading: bool = False
    error: str = ""

    batch_text_input: str = ""
    batch_job_id: str = ""
    batch_progress: int = 0
    batch_total: int = 0
    batch_results: list[BatchResultItem] = []
    batch_status: str = ""
    batch_error: str = ""
    batch_loading: bool = False
    batch_polling: bool = False
    csv_error: str = ""

    history: list[HistoryItem] = []
    history_loading: bool = False
    history_error: str = ""
    history_detail_loading: bool = False

    health_api: str = "unknown"
    health_database: str = "unknown"
    health_redis: str = "unknown"
    health_ml_model: str = "unknown"
    health_loading: bool = False
    health_error: str = ""

    sort_by: str = "health_score"
    sort_order: str = "desc"

    @rx.var
    def has_result(self) -> bool:
        return bool(self.result)

    @rx.var
    def health_score(self) -> float:
        return float(self.result.get("toxicity_score", self.result.get("health_score", 0.0)))

    @rx.var
    def health_score_pct(self) -> int:
        return int(self.health_score * 100)

    @rx.var
    def score_color(self) -> str:
        score = self.health_score
        if score < 0.4:
            return "#10B981"
        if score < 0.7:
            return "#F59E0B"
        return "#EF4444"

    @rx.var
    def smiles_display(self) -> str:
        return str(self.result.get("smiles", "-"))

    @rx.var
    def breakdown_items(self) -> list[BreakdownItem]:
        breakdown = self.result.get("breakdown", {})
        if not isinstance(breakdown, dict):
            return []

        items: list[BreakdownItem] = []
        for prop, values in breakdown.items():
            if not isinstance(values, dict):
                continue
            items.append(
                BreakdownItem(
                    property=str(prop),
                    display_name=PROPERTY_METADATA.get(str(prop), {}).get("display_name", str(prop).replace("_", " ").title()),
                    dataset_name=PROPERTY_METADATA.get(str(prop), {}).get("dataset_name", "Internal prediction task"),
                    score=float(values.get("score", 0.0)),
                    raw=float(values.get("raw", 0.0)),
                    desirability=float(values.get("desirability", 0.0)),
                    score_pct_text=f"{float(values.get('score', 0.0)) * 100:.2f}%",
                    desirability_pct_text=f"{float(values.get('desirability', 0.0)) * 100:.2f}%",
                    raw_text=f"{float(values.get('raw', 0.0)):.4f}",
                    interpretation=_interpret_desirability(str(prop), float(values.get("desirability", 0.0))),
                )
            )
        return items

    @rx.var
    def fallback_reason(self) -> str:
        return str(self.result.get("fallback_reason") or "")

    @rx.var
    def mol_svg(self) -> str:
        return str(self.result.get("mol_svg") or "")

    @rx.var
    def structural_alerts(self) -> list[StructuralAlertItem]:
        raw_alerts = self.result.get("structural_alerts", [])
        if not isinstance(raw_alerts, list):
            return []

        alerts: list[StructuralAlertItem] = []
        for alert in raw_alerts:
            if not isinstance(alert, dict):
                continue

            linked_endpoints = alert.get("linked_endpoints", [])
            if isinstance(linked_endpoints, list):
                linked_endpoints_text = ", ".join(str(item).upper() for item in linked_endpoints)
            else:
                linked_endpoints_text = ""

            alerts.append(
                StructuralAlertItem(
                    name=str(alert.get("name", "")),
                    risk_type=str(alert.get("risk_type", "")),
                    severity=str(alert.get("severity", "")),
                    explanation=str(alert.get("explanation", "")),
                    linked_endpoints_text=linked_endpoints_text,
                )
            )
        return alerts

    @rx.var
    def model_used(self) -> str:
        return str(self.result.get("model_used") or "-")

    @rx.var
    def is_cached(self) -> bool:
        return bool(self.result.get("cached", False))

    @rx.var
    def inference_ms(self) -> int:
        return int(self.result.get("inference_ms", 0))

    @rx.var
    def toxicity_band(self) -> str:
        score = self.health_score
        if score < 0.15:
            return "Minimal Predicted Toxicity Risk"
        if score < 0.30:
            return "Low Predicted Toxicity Risk"
        if score < 0.45:
            return "Mild Predicted Toxicity Risk"
        if score < 0.60:
            return "Moderate Predicted Toxicity Risk"
        if score < 0.80:
            return "High Predicted Toxicity Risk"
        return "Severe Predicted Toxicity Risk"

    @rx.var
    def toxicity_summary(self) -> str:
        score = self.health_score
        if score < 0.15:
            return "This profile suggests relatively few toxicity liabilities in early computational screening and is a stronger candidate for routine in vitro safety follow-up."
        if score < 0.30:
            return "This profile suggests a fairly favorable screening-stage safety outlook, with only limited toxicity concern signals to monitor."
        if score < 0.45:
            return "This profile suggests emerging toxicity concerns that may not block progression immediately but should be watched during lead optimization."
        if score < 0.60:
            return "This profile suggests meaningful safety liabilities that may require medicinal chemistry refinement or deeper mechanistic testing before advancing."
        if score < 0.80:
            return "This profile suggests strong toxicity-related liabilities with a significant chance of attrition in preclinical screening."
        return "This profile suggests very strong toxicity concerns and is often deprioritized unless there is a compelling strategic reason to continue."

    @rx.var
    def top_risk_drivers(self) -> list[str]:
        breakdown = self.result.get("breakdown", {})
        if not isinstance(breakdown, dict):
            return []

        driver_risks: list[tuple[str, str, float]] = []
        for task in ("dili", "herg", "clintox", "cyp3a4", "solubility", "lipophilicity"):
            values = breakdown.get(task)
            if not isinstance(values, dict):
                continue

            if task in {"dili", "herg", "clintox", "cyp3a4"}:
                risk = float(values.get("raw", 0.0))
            else:
                risk = 1.0 - float(values.get("desirability", 0.0))

            driver_risks.append(
                (
                    RISK_DRIVER_LABELS.get(task, task),
                    RISK_TYPE_LABELS.get(task, "General Risk"),
                    risk,
                )
            )

        driver_risks.sort(key=lambda item: item[2], reverse=True)
        return [f"{label} ({risk_type})" for label, risk_type, _ in driver_risks[:2]]

    @rx.var
    def top_risk_drivers_text(self) -> str:
        drivers = self.top_risk_drivers
        if not drivers:
            return ""
        return ", ".join(drivers)

    @rx.var
    def batch_progress_pct(self) -> int:
        if self.batch_total <= 0:
            return 0
        return int((self.batch_progress / self.batch_total) * 100)

    @rx.var
    def sorted_batch_results(self) -> list[BatchResultItem]:
        results = list(self.batch_results)
        reverse = self.sort_order == "desc"
        key_map = {
            "health_score": lambda item: item.health_score,
            "smiles": lambda item: item.smiles,
            "model_used": lambda item: item.model_used,
            "cached": lambda item: int(item.cached),
        }
        try:
            results.sort(key=key_map.get(self.sort_by, key_map["health_score"]), reverse=reverse)
        except Exception:
            pass
        return results

    @rx.var
    def sorted_history(self) -> list[HistoryItem]:
        items = list(self.history)
        reverse = self.sort_order == "desc"
        key_map = {
            "health_score": lambda item: item.health_score,
            "smiles": lambda item: item.smiles,
            "created_at": lambda item: item.created_at,
        }
        try:
            items.sort(key=key_map.get(self.sort_by, key_map["created_at"]), reverse=reverse)
        except Exception:
            pass
        return items

    def set_smiles(self, value: str):
        self.smiles_input = value

    def set_model(self, value: str):
        self.model_selected = value

    def set_batch_text(self, value: str):
        self.batch_text_input = value

    def set_sort(self, column: str):
        if self.sort_by == column:
            self.sort_order = "asc" if self.sort_order == "desc" else "desc"
        else:
            self.sort_by = column
            self.sort_order = "desc"

    async def predict(self):
        smiles = self.smiles_input.strip()
        if not smiles:
            self.error = "Please enter a SMILES string."
            return

        self.loading = True
        self.error = ""
        self.result = {}
        yield

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{API_URL}/predict",
                    json={"smiles": smiles, "model": self.model_selected},
                )

            if response.status_code >= 400:
                if response.status_code == 400:
                    self.error = _error_message_from_response(
                        response,
                        "Invalid SMILES string. Please check your input.",
                    )
                else:
                    self.error = _error_message_from_response(
                        response,
                        "The prediction service is unavailable right now.",
                    )
                return

            payload = response.json()
            if not isinstance(payload, dict):
                self.error = "The backend returned an invalid prediction response."
                return

            self.result = payload
            self.smiles_input = str(payload.get("smiles", smiles))
            self.error = ""
            yield rx.redirect("/result")
        except httpx.TimeoutException:
            self.error = "The prediction request took too long. Please try again."
        except httpx.ConnectError:
            self.error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.error = "An unexpected error occurred while fetching the prediction."
        finally:
            self.loading = False

    async def _start_batch_job(self, response: httpx.Response, fallback_total: int):
        if response.status_code >= 400:
            self.batch_status = "failed"
            self.batch_error = _error_message_from_response(
                response,
                "The batch request could not be started.",
            )
            return

        payload = response.json()
        if not isinstance(payload, dict):
            self.batch_status = "failed"
            self.batch_error = "The backend returned an invalid batch response."
            return

        self.batch_job_id = str(payload.get("job_id", ""))
        self.batch_status = str(payload.get("status", "queued"))
        self.batch_total = int(payload.get("total", fallback_total))
        self.batch_progress = 0
        self.batch_error = ""

    async def submit_batch_text(self):
        smiles_list = _parse_batch_text(self.batch_text_input)
        if not smiles_list:
            self.batch_error = "Enter at least one SMILES string for batch screening."
            return

        self.batch_loading = True
        self.batch_error = ""
        self.csv_error = ""
        self.batch_results = []
        self.batch_job_id = ""
        self.batch_progress = 0
        self.batch_total = 0
        self.batch_status = "queued"
        yield

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{API_URL}/batch",
                    json={"smiles_list": smiles_list},
                )
            await self._start_batch_job(response, len(smiles_list))
            if self.batch_job_id and self.batch_status in {"queued", "running"}:
                yield AppState.batch_poll_loop
        except httpx.TimeoutException:
            self.batch_status = "failed"
            self.batch_error = "The batch request timed out. Please try again."
        except httpx.ConnectError:
            self.batch_status = "failed"
            self.batch_error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.batch_status = "failed"
            self.batch_error = "An unexpected error occurred while starting the batch job."
        finally:
            self.batch_loading = False

    async def handle_upload(self, files: list[rx.UploadFile]):
        self.csv_error = ""
        self.batch_error = ""

        if not files:
            self.csv_error = "Please choose a CSV file first."
            return

        self.batch_loading = True
        self.batch_results = []
        self.batch_job_id = ""
        self.batch_progress = 0
        self.batch_total = 0
        self.batch_status = "queued"
        yield

        upload = files[0]
        filename = getattr(upload, "filename", "") or "batch.csv"

        try:
            file_bytes = await upload.read()
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{API_URL}/batch/upload",
                    files={"file": (filename, file_bytes, "text/csv")},
                )
            await self._start_batch_job(response, 0)
            if self.batch_job_id and self.batch_status in {"queued", "running"}:
                yield AppState.batch_poll_loop
        except httpx.TimeoutException:
            self.batch_status = "failed"
            self.batch_error = "The file upload timed out. Please try again."
        except httpx.ConnectError:
            self.batch_status = "failed"
            self.batch_error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.batch_status = "failed"
            self.batch_error = "An unexpected error occurred while uploading the CSV."
        finally:
            self.batch_loading = False

    async def poll_batch(self):
        if not self.batch_job_id or self.batch_status in {"complete", "failed"}:
            return

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(f"{API_URL}/batch/{self.batch_job_id}/status")

            if response.status_code >= 400:
                self.batch_status = "failed"
                self.batch_error = _error_message_from_response(
                    response,
                    "Unable to fetch batch status.",
                )
                return

            payload = response.json()
            if not isinstance(payload, dict):
                self.batch_status = "failed"
                self.batch_error = "The backend returned an invalid batch status payload."
                return

            self.batch_status = str(payload.get("status", self.batch_status))
            self.batch_progress = int(payload.get("completed", self.batch_progress))
            self.batch_total = int(payload.get("total", self.batch_total))

            if self.batch_status == "complete":
                self.batch_progress = self.batch_total
                results = payload.get("results", [])
                if isinstance(results, list):
                    self.batch_results = [
                        BatchResultItem(
                            id=str(item.get("id", "")),
                            smiles=str(item.get("smiles", "")),
                            health_score=float(item.get("toxicity_score", item.get("health_score", 0.0))),
                            model_used=str(item.get("model_used", "")),
                            cached=bool(item.get("cached", False)),
                        )
                        for item in results
                        if isinstance(item, dict)
                    ]
            elif self.batch_status == "failed":
                self.batch_error = "The batch job failed on the backend."
        except httpx.TimeoutException:
            self.batch_error = "The batch status check timed out. Retrying..."
        except httpx.ConnectError:
            self.batch_error = "Cannot reach the backend while polling batch status."
        except Exception:
            self.batch_error = "An unexpected error occurred while polling the batch job."

    @rx.event(background=True)
    async def batch_poll_loop(self):
        async with self:
            if self.batch_polling or not self.batch_job_id or self.batch_status in {"complete", "failed"}:
                return
            self.batch_polling = True

        try:
            while True:
                async with self:
                    if not self.batch_job_id or self.batch_status in {"complete", "failed"}:
                        break
                    job_id = self.batch_job_id

                try:
                    async with httpx.AsyncClient(timeout=15.0) as client:
                        response = await client.get(f"{API_URL}/batch/{job_id}/status")

                    async with self:
                        if response.status_code >= 400:
                            self.batch_status = "failed"
                            self.batch_error = _error_message_from_response(
                                response,
                                "Unable to fetch batch status.",
                            )
                            break

                        payload = response.json()
                        if not isinstance(payload, dict):
                            self.batch_status = "failed"
                            self.batch_error = "The backend returned an invalid batch status payload."
                            break

                        self.batch_status = str(payload.get("status", self.batch_status))
                        self.batch_progress = int(payload.get("completed", self.batch_progress))
                        self.batch_total = int(payload.get("total", self.batch_total))

                        if self.batch_status == "complete":
                            self.batch_progress = self.batch_total
                            results = payload.get("results", [])
                            if isinstance(results, list):
                                self.batch_results = [
                                    BatchResultItem(
                                        id=str(item.get("id", "")),
                                        smiles=str(item.get("smiles", "")),
                                        health_score=float(item.get("toxicity_score", item.get("health_score", 0.0))),
                                        model_used=str(item.get("model_used", "")),
                                        cached=bool(item.get("cached", False)),
                                    )
                                    for item in results
                                    if isinstance(item, dict)
                                ]
                            break

                        if self.batch_status == "failed":
                            self.batch_error = "The batch job failed on the backend."
                            break
                except httpx.TimeoutException:
                    async with self:
                        self.batch_error = "The batch status check timed out. Retrying..."
                except httpx.ConnectError:
                    async with self:
                        self.batch_error = "Cannot reach the backend while polling batch status."
                except Exception:
                    async with self:
                        self.batch_error = "An unexpected error occurred while polling the batch job."

                await asyncio.sleep(1)
        finally:
            async with self:
                self.batch_polling = False

    async def load_history(self):
        self.history_loading = True
        self.history_error = ""
        yield

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{API_URL}/history")

            if response.status_code >= 400:
                self.history_error = _error_message_from_response(
                    response,
                    "Failed to load prediction history.",
                )
                return

            payload = response.json()
            if not isinstance(payload, list):
                self.history_error = "The backend returned an invalid history response."
                return

            self.history = [
                HistoryItem(
                    id=str(item.get("id", "")),
                    smiles=str(item.get("smiles", "")),
                    health_score=float(item.get("toxicity_score", item.get("health_score", 0.0))),
                    toxicity_score=float(item.get("toxicity_score", item.get("health_score", 0.0))),
                    model_used=str(item.get("model_used", "")),
                    created_at=str(item.get("created_at", "")),
                )
                for item in payload
                if isinstance(item, dict)
            ]
        except httpx.TimeoutException:
            self.history_error = "Loading history took too long. Please try again."
        except httpx.ConnectError:
            self.history_error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.history_error = "An unexpected error occurred while loading history."
        finally:
            self.history_loading = False

    async def load_history_detail(self, prediction_id: str):
        if not prediction_id:
            self.history_error = "Missing prediction id."
            return

        self.history_detail_loading = True
        self.history_error = ""
        yield

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{API_URL}/history/{prediction_id}")

            if response.status_code >= 400:
                self.history_error = _error_message_from_response(
                    response,
                    "Failed to load prediction details.",
                )
                return

            payload = response.json()
            if not isinstance(payload, dict):
                self.history_error = "The backend returned an invalid prediction detail response."
                return

            self.result = payload
            self.smiles_input = str(payload.get("smiles", self.smiles_input))
            yield rx.redirect("/result")
        except httpx.TimeoutException:
            self.history_error = "Loading prediction details took too long. Please try again."
        except httpx.ConnectError:
            self.history_error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.history_error = "An unexpected error occurred while loading prediction details."
        finally:
            self.history_detail_loading = False

    async def load_health(self):
        self.health_loading = True
        self.health_error = ""
        yield

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(f"{API_URL}/health")

            if response.status_code >= 400:
                self.health_error = _error_message_from_response(
                    response,
                    "Failed to load backend health status.",
                )
                return

            payload = response.json()
            if not isinstance(payload, dict):
                self.health_error = "The backend returned an invalid health response."
                return

            self.health_api = str(payload.get("api", "unknown"))
            self.health_database = str(payload.get("database", "unknown"))
            self.health_redis = str(payload.get("redis", "unknown"))
            self.health_ml_model = str(payload.get("ml_model", "unknown"))
        except httpx.TimeoutException:
            self.health_error = "Health check timed out. Please try again."
        except httpx.ConnectError:
            self.health_error = BACKEND_UNREACHABLE_MESSAGE
        except Exception:
            self.health_error = "An unexpected error occurred while loading health status."
        finally:
            self.health_loading = False

    def reuse_smiles(self, smiles: str):
        self.smiles_input = smiles
        return rx.redirect("/")
