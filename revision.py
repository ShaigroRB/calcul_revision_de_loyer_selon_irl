#!/usr/bin/env python3
"""
Calculateur de révision de loyer (IRL)
---------------------------------------
Outil simple en Tkinter (bibliothèque standard, aucune dépendance externe)
pour calculer la révision annuelle de loyer selon l'indice IRL, et le
détail du loyer à payer pour un mois "à cheval" entre l'ancien et le
nouveau loyer (calcul au prorata des jours).

Formules utilisées :
    variation IRL (%)   = (IRL_nouveau - IRL_ancien) / IRL_ancien * 100
    nouveau loyer        = loyer_actuel * IRL_nouveau / IRL_ancien
    prorata ancien loyer = loyer_actuel / jours_total_mois * jours_ancien
    prorata nouveau loyer= nouveau_loyer / jours_total_mois * jours_restants
    loyer si % arrondi   = loyer_actuel * (1 + variation_arrondie_2dec / 100)

Remarque : pour calculer un prorata journalier, il faut connaître le
nombre total de jours du mois en cours en plus des "jours restants"
(jours à compter à partir de la date d'application du nouveau loyer).
Le champ "Jours restants (au nouveau loyer)" + le champ "Jours total
du mois" permettent de déduire les jours restants à l'ancien loyer
(jours_total - jours_restants).
"""

import tkinter as tk
from tkinter import ttk, messagebox


def format_number(value, decimals=None):
    """Formate un nombre. Si decimals est None, affiche la valeur brute
    (précision flottante complète, sans arrondi artificiel)."""
    if decimals is None:
        # Affiche jusqu'à 10 décimales en supprimant les zéros inutiles
        s = f"{value:.10f}".rstrip("0").rstrip(".")
        return s if s not in ("", "-") else "0"
    return f"{value:.{decimals}f}"


class RentCalculatorApp:
    def __init__(self, root):
        self.root = root
        root.title("Calcul de révision de loyer (IRL)")
        root.resizable(False, False)

        pad = {"padx": 8, "pady": 4}

        entry_frame = ttk.Frame(root, padding=12)
        entry_frame.grid(row=0, column=0, sticky="nsew")

        self.fields = {}
        labels_and_keys = [
            ("Loyer actuel (€)", "loyer_actuel"),
            ("Indice IRL du trimestre concerné (nouveau)", "irl_nouveau"),
            ("Indice IRL du même trimestre, année précédente (ancien)", "irl_ancien"),
            ("Jours total du mois en cours", "jours_total"),
            ("Jours restants dans le mois (au nouveau loyer)", "jours_restants"),
        ]

        for i, (label_text, key) in enumerate(labels_and_keys):
            lbl = ttk.Label(entry_frame, text=label_text)
            lbl.grid(row=i, column=0, sticky="w", **pad)
            entry = ttk.Entry(entry_frame, width=20)
            entry.grid(row=i, column=1, **pad)
            self.fields[key] = entry

        calc_btn = ttk.Button(entry_frame, text="Calculer", command=self.calculate)
        calc_btn.grid(row=len(labels_and_keys), column=0, columnspan=2, pady=10)

        result_frame = ttk.LabelFrame(root, text="Résultats", padding=12)
        result_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        self.result_text = tk.Text(result_frame, width=80, height=22, state="disabled",
                                    wrap="word", font=("Consolas", 10))
        self.result_text.grid(row=0, column=0)

    def get_float(self, key, label):
        raw = self.fields[key].get().strip().replace(",", ".")
        if raw == "":
            raise ValueError(f"Le champ « {label} » est vide.")
        try:
            return float(raw)
        except ValueError:
            raise ValueError(f"Le champ « {label} » doit être un nombre valide.")

    def calculate(self):
        try:
            loyer_actuel = self.get_float("loyer_actuel", "Loyer actuel")
            irl_nouveau = self.get_float("irl_nouveau", "Indice IRL nouveau")
            irl_ancien = self.get_float("irl_ancien", "Indice IRL ancien")
            jours_total = self.get_float("jours_total", "Jours total du mois")
            jours_restants = self.get_float("jours_restants", "Jours restants")

            if irl_ancien == 0:
                raise ValueError("L'indice IRL ancien ne peut pas être égal à 0.")
            if jours_total <= 0:
                raise ValueError("Le nombre de jours total du mois doit être positif.")
            if jours_restants < 0 or jours_restants > jours_total:
                raise ValueError("Les jours restants doivent être compris entre 0 et le total du mois.")

        except ValueError as e:
            messagebox.showerror("Erreur de saisie", str(e))
            return

        # --- Calculs ---
        variation_pct = (irl_nouveau - irl_ancien) / irl_ancien * 100
        nouveau_loyer = loyer_actuel * irl_nouveau / irl_ancien
        nouveau_loyer_arrondi = round(nouveau_loyer, 2)

        jours_ancien = jours_total - jours_restants
        prorata_ancien = loyer_actuel / jours_total * jours_ancien
        prorata_nouveau = nouveau_loyer_arrondi / jours_total * jours_restants
        total_mois = prorata_ancien + prorata_nouveau

        prorata_ancien_arrondi = round(prorata_ancien, 2)
        prorata_nouveau_arrondi = round(prorata_nouveau, 2)
        total_mois_selon_arrondi = prorata_ancien_arrondi + prorata_nouveau_arrondi

        variation_arrondie = round(variation_pct, 2)
        loyer_arrondi_pct = loyer_actuel * (1 + variation_arrondie / 100)

        # --- Affichage ---
        lines = []
        lines.append("── Révision annuelle du loyer ──")
        lines.append(f"Variation IRL : {format_number(variation_pct, 4)} %")
        lines.append(f"  -> ({format_number(irl_nouveau)} - {format_number(irl_ancien)}) "
                      f"/ {format_number(irl_ancien)} x 100 = {format_number(variation_pct, 4)} %")
        lines.append(f"Nouveau loyer (sans arrondi) : {format_number(nouveau_loyer)} € "
                      f"(arrondi : {format_number(nouveau_loyer_arrondi, 2)} €)")
        lines.append(f"  -> {format_number(loyer_actuel)} € x {format_number(irl_nouveau)} "
                      f"/ {format_number(irl_ancien)} = {format_number(nouveau_loyer)} €")
        lines.append("")
        lines.append("── Détail du loyer du mois en cours ──")
        lines.append(f"Jours à l'ancien loyer : {format_number(jours_ancien)} j")
        lines.append(f"  -> {format_number(loyer_actuel)} € / {format_number(jours_total)} j "
                      f"x {format_number(jours_ancien)} j = {format_number(prorata_ancien)} €")
        lines.append(f"Jours au nouveau loyer : {format_number(jours_restants)} j")
        lines.append(f"  -> {format_number(nouveau_loyer_arrondi, 2)} € / {format_number(jours_total)} j "
                      f"x {format_number(jours_restants)} j = {format_number(prorata_nouveau)} €")
        lines.append(f"Total à payer ce mois-ci           : {format_number(total_mois)} € "
                      f"(arrondi : {format_number(round(total_mois, 2), 2)} €)")
        lines.append(f"Total à payer ce mois-ci selon arrondi : {format_number(prorata_ancien_arrondi, 2)} € "
                      f"+ {format_number(prorata_nouveau_arrondi, 2)} € "
                      f"= {format_number(total_mois_selon_arrondi, 2)} €")
        lines.append("")
        lines.append("── Loyer si variation IRL arrondie à 2 décimales ──")
        lines.append(f"Variation arrondie : {format_number(variation_arrondie, 2)} %")
        lines.append(f"Loyer correspondant : {format_number(loyer_arrondi_pct)} € "
                      f"(arrondi : {format_number(round(loyer_arrondi_pct, 2), 2)} €)")
        lines.append(f"  -> {format_number(loyer_actuel)} € x (1 + {format_number(variation_arrondie, 2)} "
                      f"/ 100) = {format_number(loyer_arrondi_pct)} €")

        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, "\n".join(lines))
        self.result_text.configure(state="disabled")


def main():
    root = tk.Tk()
    app = RentCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
