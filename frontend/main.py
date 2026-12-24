import flet as ft

def main(page: ft.Page):
    page.title = "SmartStay"
    page.add(
        ft.Text("SmartStay", size=30, weight=ft.FontWeight.BOLD),
        ft.Text("Hospitality Management Platform"),
    )

ft.run(main)
