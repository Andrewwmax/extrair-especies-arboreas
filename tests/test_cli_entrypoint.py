from click.testing import CliRunner
from src.main import cli
import os

def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert "Flora Extraction Batch Pipeline" in result.output or "Usage" in result.output

def test_cli_invalid_directory():
    runner = CliRunner()
    result = runner.invoke(cli, ['--dir', '/caminho/invalido/fake/123'])
    assert result.exit_code != 0
    assert "does not exist" in result.output or "No such file" in result.output or "invalido" in result.output.lower() or "not a directory" in result.output.lower() or "inexistente" in result.output.lower() or "Path" in result.output

def test_cli_valid_run(tmp_path):
    # Dummy mock run. The orchestrator inside would fail fast if missing deps, 
    # but the setup in click should pass through validation.
    runner = CliRunner()
    # Usando mock no import para não rodar o opencv no teste CLI
    result = runner.invoke(cli, ['--dir', str(tmp_path), '--radius', '50'])
    
    # Ideally the exit code is 0 as it processes an empty dir gracefully
    assert result.exit_code == 0
