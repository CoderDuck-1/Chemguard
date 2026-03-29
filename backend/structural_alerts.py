from __future__ import annotations

from typing import Any

from rdkit import Chem


ALERT_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "Aromatic amine",
        "risk_type": "Liver / Clinical Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "moderate",
        "explanation": "Aromatic amines are commonly monitored as metabolism-related structural alerts in early safety screening.",
        "smarts": "[NX3;H2,H1;!$(NC=O)]-[a]",
    },
    {
        "name": "Nitro aromatic",
        "risk_type": "Liver / Clinical Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "high",
        "explanation": "Nitro aromatic motifs are widely treated as structural alerts because they can be associated with reactive metabolism and toxicity liabilities.",
        "smarts": "[a][N+](=O)[O-]",
    },
    {
        "name": "Michael acceptor",
        "risk_type": "Reactive / Liver Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "high",
        "explanation": "Michael acceptors are electrophilic motifs that can react covalently with biological nucleophiles and are often flagged as safety liabilities.",
        "smarts": "[C,c]=[C,c]-[C](=O)[N,O,S]",
    },
    {
        "name": "Aldehyde",
        "risk_type": "Reactive Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "high",
        "explanation": "Aldehydes are reactive functional groups and are commonly flagged as structural alerts in medicinal chemistry triage.",
        "smarts": "[CX3H1](=O)[#6]",
    },
    {
        "name": "Epoxide",
        "risk_type": "Reactive Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "high",
        "explanation": "Epoxides are strained electrophiles that can undergo covalent reactions and are often treated as toxicity alerts.",
        "smarts": "[OX2r3]1[CX4r3][CX4r3]1",
    },
    {
        "name": "Alkyl halide",
        "risk_type": "Reactive Toxicity",
        "linked_endpoints": ["clintox"],
        "severity": "moderate",
        "explanation": "Alkyl halides can behave as electrophiles and are commonly reviewed as potential structural liabilities.",
        "smarts": "[CX4][Cl,Br,I]",
    },
    {
        "name": "Hydrazine / hydrazone",
        "risk_type": "Liver / Clinical Toxicity",
        "linked_endpoints": ["dili", "clintox"],
        "severity": "high",
        "explanation": "Hydrazine-like motifs are frequently tracked as safety alerts due to their association with reactive metabolism and toxicity.",
        "smarts": "[NX3,NX2]-[NX3,NX2]",
    },
    {
        "name": "Lipophilic basic amine motif",
        "risk_type": "Cardiac Toxicity",
        "linked_endpoints": ["herg"],
        "severity": "moderate",
        "explanation": "Lipophilic basic amine motifs are commonly associated with higher hERG liability in medicinal chemistry screening.",
        "smarts": "[a]-[CH2]-[NX3;H0,H1;!$(NC=O)]([#6])[#6]",
    },
]

for alert in ALERT_DEFINITIONS:
    alert["pattern"] = Chem.MolFromSmarts(alert["smarts"])


def find_structural_alerts(mol: Chem.Mol) -> tuple[list[dict[str, Any]], set[int], set[int]]:
    alerts: list[dict[str, Any]] = []
    atom_indices: set[int] = set()
    bond_indices: set[int] = set()

    for alert in ALERT_DEFINITIONS:
        pattern = alert["pattern"]
        if pattern is None:
            continue

        matches = mol.GetSubstructMatches(pattern)
        if not matches:
            continue

        matched_atoms = sorted({idx for match in matches for idx in match})
        matched_bonds: set[int] = set()
        for bond in mol.GetBonds():
            if bond.GetBeginAtomIdx() in matched_atoms and bond.GetEndAtomIdx() in matched_atoms:
                matched_bonds.add(bond.GetIdx())

        atom_indices.update(matched_atoms)
        bond_indices.update(matched_bonds)

        alerts.append(
            {
                "name": alert["name"],
                "risk_type": alert["risk_type"],
                "linked_endpoints": alert["linked_endpoints"],
                "severity": alert["severity"],
                "explanation": alert["explanation"],
                "atom_indices": matched_atoms,
            }
        )

    return alerts, atom_indices, bond_indices
