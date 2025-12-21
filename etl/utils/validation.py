"""
Data validation utilities
Validates data quality and schema compliance
"""

from typing import List
from dataclasses import dataclass
import pandas as pd
from loguru import logger


@dataclass
class ValidationResult:
    """Result of data validation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    record_count: int
    
    def __str__(self):
        return (
            f"Validation Result: {'PASS' if self.is_valid else 'FAIL'}\n"
            f"Records: {self.record_count}\n"
            f"Errors: {len(self.errors)}\n"
            f"Warnings: {len(self.warnings)}"
        )


class DataValidator:
    """Validates data quality"""
    
    def __init__(self):
        self.required_columns = [
            "event_id",
            "transaction_id",
            "event_timestamp",
            "settlement_date",
            "amount",
            "currency",
            "source_entity_type",
            "target_entity_type",
            "flow_type",
            "is_domestic"
        ]
    
    def validate(self, data: pd.DataFrame) -> ValidationResult:
        """
        Validate transformed data
        
        Args:
            data: DataFrame to validate
            
        Returns:
            ValidationResult object
        """
        errors = []
        warnings = []
        
        if data.empty:
            warnings.append("Dataset is empty")
            return ValidationResult(
                is_valid=True,
                errors=errors,
                warnings=warnings,
                record_count=0
            )
        
        # Check required columns
        missing_columns = set(self.required_columns) - set(data.columns)
        if missing_columns:
            errors.append(f"Missing required columns: {missing_columns}")
        
        # Check for nulls in critical fields
        for col in ["event_id", "transaction_id", "amount", "settlement_date"]:
            if col in data.columns:
                null_count = data[col].isna().sum()
                if null_count > 0:
                    errors.append(f"Found {null_count} null values in {col}")
        
        # Validate amounts
        if "amount" in data.columns:
            negative_amounts = (data["amount"] < 0).sum()
            if negative_amounts > 0:
                errors.append(f"Found {negative_amounts} negative amounts")
            
            zero_amounts = (data["amount"] == 0).sum()
            if zero_amounts > 0:
                warnings.append(f"Found {zero_amounts} zero amounts")
        
        # Check for duplicates
        if "transaction_id" in data.columns:
            duplicates = data["transaction_id"].duplicated().sum()
            if duplicates > 0:
                errors.append(f"Found {duplicates} duplicate transaction_ids")
        
        # Validate dates
        if "event_timestamp" in data.columns and "settlement_date" in data.columns:
            # Event should be before or on settlement date
            # TODO: Implement date logic validation
            pass
        
        is_valid = len(errors) == 0
        
        result = ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            record_count=len(data)
        )
        
        if not is_valid:
            logger.error(f"Validation failed: {errors}")
        elif warnings:
            logger.warning(f"Validation warnings: {warnings}")
        else:
            logger.info("Validation passed")
        
        return result
