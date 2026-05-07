import pytest
import os

@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    # Add a column for the visualization
    cells.insert(2, "<th>Visualization</th>")

@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    # If the test case is our BER sweep, embed the image
    if report.passed and "test_bpsk_ber_performance" in report.nodeid:
        img_path = "../ber_sweep_result.png"
        html = f'<div><img src="{img_path}" alt="BER Curve" style="width:300px;" onclick="window.open(this.src)"></div>'
        cells.insert(2, f"<td>{html}</td>")
    else:
        cells.insert(2, "<td>No plot available</td>")