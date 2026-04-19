import json
import re
from hashlib import sha1
from pathlib import Path
from typing import Any

import pandas as pd


class DataLoader:
    """Loads product review data from CSV or JSON into a normalized structure."""

    def __init__(self, dataset_path: Path, grouping_strategy: str = "product_id") -> None:
        self.dataset_path = dataset_path
        self.grouping_strategy = grouping_strategy

    def load(self) -> dict[str, dict[str, Any]]:
        suffix = self.dataset_path.suffix.lower()
        if suffix == ".csv":
            return self._load_csv()
        if suffix == ".json":
            return self._load_json()
        raise ValueError(f"Unsupported dataset format: {suffix}")

    def _load_csv(self) -> dict[str, dict[str, Any]]:
        dataframe = pd.read_csv(self.dataset_path, engine="python", on_bad_lines="skip")
        column_lookup = {str(column).strip().lower(): column for column in dataframe.columns}

        product_id_column = self._resolve_column(column_lookup, ["product_id", "productid"])
        product_name_column = self._resolve_column(column_lookup, ["product_name", "name", "productname"])
        product_description_column = self._resolve_column(
            column_lookup,
            ["product_description", "description", "category"],
            required=False,
        )
        review_text_column = self._resolve_column(column_lookup, ["review_text", "reviews", "review"])

        products: dict[str, dict[str, Any]] = {}
        for row in dataframe.to_dict(orient="records"):
            source_product_id = str(row.get(product_id_column, "")).strip()
            product_name = str(row.get(product_name_column, "")).strip()
            product_description = (
                str(row.get(product_description_column, "")).strip()
                if product_description_column
                else ""
            )

            group_key = self._build_group_key(
                source_product_id=source_product_id,
                product_name=product_name,
                product_description=product_description,
            )
            if not group_key:
                continue

            product_id = (
                source_product_id
                if self.grouping_strategy == "product_id"
                else self._build_grouped_product_id(group_key)
            )

            if product_id not in products:
                products[product_id] = {
                    "product_id": product_id,
                    "name": product_name,
                    "description": product_description,
                    "reviews": [],
                }
            else:
                if not products[product_id]["name"] and product_name:
                    products[product_id]["name"] = product_name
                if not products[product_id]["description"] and product_description:
                    products[product_id]["description"] = product_description

            review_text = str(row.get(review_text_column, "")).strip()
            if review_text:
                products[product_id]["reviews"].append(
                    {
                        "text": review_text,
                        "source_product_id": source_product_id,
                        "source_name": product_name,
                    }
                )

        return products

    def _resolve_column(
        self,
        column_lookup: dict[str, str],
        candidates: list[str],
        required: bool = True,
    ) -> str | None:
        for candidate in candidates:
            if candidate in column_lookup:
                return column_lookup[candidate]
        if required:
            raise ValueError(
                f"Dataset missing required column. Expected one of: {', '.join(candidates)}"
            )
        return None

    def _build_group_key(
        self,
        source_product_id: str,
        product_name: str,
        product_description: str,
    ) -> str:
        if self.grouping_strategy == "product_id":
            return source_product_id

        normalized_name = self._normalize_product_name(product_name)
        if not normalized_name:
            return source_product_id
        normalized_description = re.sub(r"\s+", " ", product_description.lower()).strip()
        return f"{normalized_description}|{normalized_name}" if normalized_description else normalized_name

    def _build_grouped_product_id(self, group_key: str) -> str:
        digest = sha1(group_key.encode("utf-8")).hexdigest()[:12]
        return f"grp_{digest}"

    def _normalize_product_name(self, product_name: str) -> str:
        lowered = product_name.lower().strip()
        if not lowered:
            return ""
        no_parentheses = re.sub(r"\([^)]*\)", " ", lowered)
        before_pipe = no_parentheses.split("|")[0]
        before_comma = before_pipe.split(",")[0]
        cleaned = re.sub(r"[^a-z0-9 ]+", " ", before_comma)
        collapsed = re.sub(r"\s+", " ", cleaned).strip()
        return collapsed

    def _load_json(self) -> dict[str, dict[str, Any]]:
        with self.dataset_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        records = payload.get("products") if isinstance(payload, dict) else payload
        if not isinstance(records, list):
            raise ValueError("JSON dataset must contain a list of products or {'products': [...]} format")

        products: dict[str, dict[str, Any]] = {}
        for item in records:
            product_id = str(item.get("product_id", "")).strip()
            if not product_id:
                continue
            products[product_id] = {
                "product_id": product_id,
                "name": str(item.get("product_name", item.get("name", ""))).strip(),
                "description": str(item.get("product_description", item.get("description", ""))).strip(),
                "reviews": [str(text).strip() for text in item.get("reviews", []) if str(text).strip()],
            }
        return products
