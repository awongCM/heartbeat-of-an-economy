#!/usr/bin/env python3
"""
Smoke test for Spark integration
Validates that both pandas and Spark modes are properly configured
"""

import sys
from pathlib import Path

def test_pandas_mode():
    """Test that pandas mode (default) is still functional"""
    print("\n✓ Testing pandas mode...")
    
    try:
        from etl.extractors.supabase_extractor import SupabaseExtractor
        from etl.transformers.money_flow_transformer import MoneyFlowTransformer
        from etl.loaders.iceberg_loader import IcebergLoader
        print("  ✓ Pandas components import successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import pandas components: {e}")
        return False
    
    try:
        from etl.run_pipeline import run_full_pipeline, run_incremental_pipeline
        print("  ✓ Pipeline functions import successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import pipeline functions: {e}")
        return False
    
    return True


def test_spark_mode():
    """Test that Spark mode components are available"""
    print("\n✓ Testing Spark mode...")
    
    try:
        from etl.extractors.spark_supabase_extractor import SparkSupabaseExtractor
        from etl.transformers.spark_money_flow_transformer import SparkMoneyFlowTransformer
        from etl.loaders.spark_iceberg_loader import SparkIcebergLoader
        from etl.utils.spark_session import SparkSessionFactory
        print("  ✓ Spark components import successfully")
    except ImportError as e:
        print(f"  ⚠ Spark components not available (install with: pip install -e '.[spark]')")
        print(f"    Error: {e}")
        return "skipped"
    
    # Check if PySpark is installed
    try:
        import pyspark
        print(f"  ✓ PySpark {pyspark.__version__} is installed")
    except ImportError:
        print("  ⚠ PySpark not installed (Spark mode unavailable)")
        return "skipped"
    
    return True


def test_configuration():
    """Test that configuration files are valid"""
    print("\n✓ Testing configuration...")
    
    config_path = Path("config/pipeline.yml")
    if not config_path.exists():
        print("  ✗ config/pipeline.yml not found")
        return False
    
    try:
        import yaml
        with open(config_path) as f:
            config = yaml.safe_load(f)
        
        # Check for spark section
        if "pipeline" in config and "spark" in config["pipeline"]:
            print("  ✓ Spark configuration found in pipeline.yml")
        else:
            print("  ⚠ Spark configuration not found in pipeline.yml")
            return False
        
    except Exception as e:
        print(f"  ✗ Failed to load configuration: {e}")
        return False
    
    return True


def test_scripts():
    """Test that new scripts exist and are valid"""
    print("\n✓ Testing scripts...")
    
    script_path = Path("scripts/run_large_scale_reprocessing.py")
    if not script_path.exists():
        print("  ✗ scripts/run_large_scale_reprocessing.py not found")
        return False
    
    print("  ✓ Large-scale reprocessing script exists")
    
    try:
        import py_compile
        py_compile.compile(str(script_path), doraise=True)
        print("  ✓ Script compiles successfully")
    except SyntaxError as e:
        print(f"  ✗ Script has syntax errors: {e}")
        return False
    
    return True


def test_documentation():
    """Test that documentation files exist"""
    print("\n✓ Testing documentation...")
    
    docs = [
        "docs/SPARK_INTEGRATION.md",
        "docs/ETL_QUICK_REFERENCE.md",
        "docs/SPARK_INTEGRATION_SUMMARY.md"
    ]
    
    for doc in docs:
        if not Path(doc).exists():
            print(f"  ✗ {doc} not found")
            return False
    
    print(f"  ✓ All {len(docs)} documentation files exist")
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("Spark Integration Smoke Tests")
    print("=" * 60)
    
    results = {
        "Pandas Mode": test_pandas_mode(),
        "Spark Mode": test_spark_mode(),
        "Configuration": test_configuration(),
        "Scripts": test_scripts(),
        "Documentation": test_documentation()
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    for test_name, result in results.items():
        if result is True:
            status = "✓ PASS"
        elif result == "skipped":
            status = "⚠ SKIPPED"
        else:
            status = "✗ FAIL"
        print(f"{status:12} {test_name}")
    
    # Determine exit code
    failed = [k for k, v in results.items() if v is False]
    skipped = [k for k, v in results.items() if v == "skipped"]
    
    print("\n" + "=" * 60)
    if failed:
        print(f"❌ {len(failed)} test(s) failed")
        return 1
    elif skipped:
        print(f"⚠️  {len(skipped)} test(s) skipped (Spark not installed)")
        print("✅ All available components tested successfully")
        print("\nTo enable Spark mode:")
        print("  pip install -e '.[spark]'")
        return 0
    else:
        print("✅ All tests passed!")
        return 0


if __name__ == "__main__":
    sys.exit(main())
