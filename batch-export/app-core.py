import os
from pathlib import Path

from reports import Report, load_report
from shiny import App, Inputs, Outputs, Session, reactive, render, req, ui

# Only use synthetic data. Everyone visiting the app sees the same reports.
reports = {
    "Monday": Report("monday", 60, 0, 9000),
    "Tuesday": Report("tuesday", 105, 2, 18000),
}
if path := os.getenv("SHINY_TIMESHEET_RECEIPT"):
    reports["Local worker"] = load_report(Path(path))

app_ui = ui.page_fluid(
    ui.h2("Timesheet export"),
    ui.p("Prepare a CSV, then inspect another batch before downloading."),
    ui.layout_columns(
        ui.card(
            ui.card_header("Inspect a batch"),
            ui.input_radio_buttons("batch", "Source", list(reports), selected="Monday"),
            ui.output_text("preview"),
            ui.input_action_button("prepare", "Prepare CSV"),
        ),
        ui.card(
            ui.card_header("Prepared CSV"),
            ui.output_ui("prepared"),
        ),
    ),
)


def server(input: Inputs, output: Outputs, session: Session):
    # Each browser session keeps its own selection until the next click.
    snapshot = reactive.value[Report | None](None)

    @reactive.calc
    def selected():
        return req(reports.get(input.batch()))

    @render.text
    def preview():
        return selected().summary()

    @reactive.effect
    @reactive.event(input.prepare)
    def prepare_csv():
        snapshot.set(selected())

    @render.ui
    def prepared():
        report = snapshot()
        if report is None:
            return ui.p("Choose a batch and prepare its CSV.")
        return ui.div(
            ui.p("Batch ", ui.code(report.revision)),
            ui.p(report.summary()),
            ui.download_button("download", "Download prepared CSV"),
        )

    @render.download_button(filename="timesheet.csv", media_type="text/csv")
    def download():
        # Reading input.batch() here could export a different report.
        yield req(snapshot()).csv()


app = App(app_ui, server)
