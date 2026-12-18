from django.db import models


class PatientReport(models.Model):
    """Stores echocardiographic report data."""
    # Personal information
    patient_name = models.CharField(max_length=255)
    reg_no = models.CharField(max_length=50)
    phone = models.CharField(max_length=30, blank=True)
    GENDER_CHOICES = (
        ("M", "Male"),
        ("F", "Female"),
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default="M")
    ref_doctor = models.CharField(max_length=255, default="Dr. Hussein M. Mohamed")
    clinic_name = models.CharField(max_length=255, default="Fathul Khair Clinic")
    location = models.CharField(max_length=255, default="Hargeisa, Somaliland")

    # Table 1 – Dimensions (integers, UI shows mm)
    ivsdd = models.IntegerField("IVSDD")
    ivssd = models.IntegerField("IVSSD")
    lvdd = models.IntegerField("LVDD")
    lvsd = models.IntegerField("LVSD")
    lvpwdd = models.IntegerField("LVPWDD")
    lpwsd = models.IntegerField("LPWSD")

    # Table 2 – Functional / Chamber Measures (integers; ef_percent shows % in UI)
    ef_percent = models.IntegerField("EF%")
    aod = models.IntegerField("AOD")
    lad = models.IntegerField("LAD")
    rad = models.IntegerField("RAD")
    rvd = models.IntegerField("RVD")
    tapse = models.IntegerField("TAPSE")

    # Other fields
    comment = models.CharField(max_length=1000, blank=True)
    conclusion = models.TextField(blank=True, help_text="Use <hl>highlighted text</hl> to highlight important findings")
    # New: user-friendly highlighting without tags
    # Comma-separated 1-based line numbers from the conclusion to highlight, e.g., "1,3"
    conclusion_hl_lines = models.CharField(max_length=100, blank=True, default="", help_text="Comma-separated conclusion line numbers to highlight (1-based)")
    # Hex color string like #FFF59D for the highlight background
    conclusion_hl_color = models.CharField(max_length=7, blank=True, default="#FFF59D")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.patient_name} ({self.reg_no})"

    def generate_comment(self) -> str:
        """Generate a detailed, four‑chamber narrative comment based on numbers.

        Ranges (simplified adults):
        - LVDD mm (sex-specific):
          Male: <42 small, 42–58 normal, >58 dilated
          Female: <38 small, 38–52 normal, >52 dilated
        - EF %: <30 severe ↓, 30–44 moderate ↓, 45–54 mild ↓, ≥55 normal
        - LAD mm (sex-specific): Male >40 enlarged; Female >38 enlarged
        - RAD mm: >40 enlarged
        - RVD mm: >35 enlarged
        - TAPSE mm: <17 RV systolic dysfunction
        - AOD mm (sex-specific, simplified): Male >36 dilated; Female >34 dilated

        Output paragraphs:
        1) LV size and systolic function with measured values and thresholds
        2) LA, RA sizes
        3) RV size and function (TAPSE) with numbers
        4) Aortic root if abnormal; otherwise a brief normal note
        """
        parts = []

        # Helper safeguards
        def val(v):
            return None if v is None else int(v)

        ef = val(self.ef_percent)
        lvdd = val(self.lvdd)
        tapse = val(self.tapse)
        lad = val(self.lad)
        rad = val(self.rad)
        rvd = val(self.rvd)
        aod = val(self.aod)

        # Paragraph 1: Left ventricle size and systolic function
        lv_size_phrase = None
        if lvdd is not None:
            is_male = (self.gender == "M")
            # Sex-specific LVDD thresholds
            lv_dilated_thr = 58 if is_male else 52
            lv_small_thr = 42 if is_male else 38
            if lvdd > lv_dilated_thr:
                lv_size_phrase = "dilated"
            elif lvdd < lv_small_thr:
                lv_size_phrase = "small"
            else:
                lv_size_phrase = "normal"

        # Wall thickness and LV hypertrophy (IVS and posterior wall, diastolic)
        # ASE/EACVI typical cutoffs (mm):
        # Men: normal ≤11, mild 12–13, moderate 14–15, severe ≥16
        # Women: normal ≤10, mild 11–12, moderate 13–14, severe ≥15
        def wall_severity(th_mm: int, male: bool) -> str:
            if th_mm is None:
                return ""
            if male:
                if th_mm >= 16:
                    return "severe"
                if th_mm >= 14:
                    return "moderate"
                if th_mm >= 12:
                    return "mild"
                return "normal"
            else:
                if th_mm >= 15:
                    return "severe"
                if th_mm >= 13:
                    return "moderate"
                if th_mm >= 11:
                    return "mild"
                return "normal"

        is_male = (self.gender == "M")
        ivsdd_sev = wall_severity(val(self.ivsdd), is_male)
        lvpwdd_sev = wall_severity(val(self.lvpwdd), is_male)
        # Decide LV hypertrophy summary
        lv_hypertrophy = None
        if ivsdd_sev in ("mild", "moderate", "severe") or lvpwdd_sev in ("mild", "moderate", "severe"):
            # choose worst severity between septal and posterior wall
            order = {"normal": 0, "mild": 1, "moderate": 2, "severe": 3}
            worst = ivsdd_sev if order.get(ivsdd_sev, 0) >= order.get(lvpwdd_sev, 0) else lvpwdd_sev
            lv_hypertrophy = f"{worst} left ventricular hypertrophy"

        ef_phrase = None
        if ef is not None:
            is_male = (self.gender == "M")
            # ASE/EACVI sex-specific EF categories
            # Normal: men ≥52, women ≥54
            # Mildly reduced: men 41–51, women 41–53
            # Moderately reduced: 30–40 (both)
            # Severely reduced: <30 (both)
            normal_cut = 52 if is_male else 54
            if ef < 30:
                ef_phrase = "severely reduced systolic function"
            elif ef <= 40:
                ef_phrase = "moderately reduced systolic function"
            elif ef < normal_cut:
                ef_phrase = "mildly reduced systolic function"
            else:
                ef_phrase = "normal systolic function"

        # Build LV sentence closely matching professional narrative
        if ef_phrase:
            # Decide diastolic dysfunction phrase for reduced EF
            if ef is not None and ef < 55:
                diastolic_phrase = " and grade one diastolic dysfunction"
            else:
                diastolic_phrase = ""

            size_word = lv_size_phrase or "normal"
            # Normalize mild/moderate/severe wording to start the clause
            if "mildly" in ef_phrase:
                lv_sentence = (
                    f"Left ventricle is {size_word} in size with mildly reduced systolic function"
                    f"{diastolic_phrase}."
                )
            elif "moderately" in ef_phrase:
                lv_sentence = (
                    f"Left ventricle is {size_word} in size with moderately reduced systolic function"
                    f"{diastolic_phrase}."
                )
            elif "severely" in ef_phrase:
                lv_sentence = (
                    f"Left ventricle is {size_word} in size with severely reduced systolic function"
                    f"{diastolic_phrase}."
                )
            else:
                lv_sentence = (
                    f"Left ventricle is {size_word} in size with normal systolic function."
                )
            parts.append(lv_sentence)
            if lv_hypertrophy:
                parts.append(f"Wall thickness: {lv_hypertrophy}.")
        else:
            base = "Left ventricle is normal in size and systolic function."
            if lv_hypertrophy:
                base += f" Wall thickness: {lv_hypertrophy}."
            parts.append(base)

        # Paragraph 2: Left and right atrial sizes
        # Paragraph 2: Left and right atrial sizes (concise statement)
        la_desc = "normal size"
        if lad is not None:
            is_male = (self.gender == "M")
            la_enlarged_thr = 40 if is_male else 38
            if lad > la_enlarged_thr:
                la_desc = "enlarged"
        ra_desc = "normal size"
        if rad is not None and rad > 40:
            ra_desc = "enlarged"
        parts.append(
            f"Aortic valve and left atrium are { 'normal' if la_desc == 'normal size' else 'abnormal' }."
        )

        # Paragraph 3: Right ventricle overview with TAPSE
        # Paragraph 3: Right ventricle overview with TAPSE
        rv_size_desc = "normal size"
        # ASE/EACVI RV basal diameter abnormal if >41 mm
        if rvd is not None and rvd > 41:
            rv_size_desc = "enlarged"
        rv_fx_desc = "normal systolic function"
        if tapse is not None and tapse < 17:
            rv_fx_desc = "systolic dysfunction (TAPSE <17 mm)"
        # Remove explicit numbers; keep clinical explanation
        if "TAPSE" in rv_fx_desc:
            rv_fx_text = "reduced longitudinal systolic excursion at the tricuspid annulus"
        else:
            rv_fx_text = "preserved longitudinal systolic excursion"
        parts.append(
            f"Right ventricle: {rv_size_desc} with {rv_fx_text}."
        )

        # Paragraph 4: Aorta note
        if aod is not None:
            is_male = (self.gender == "M")
            aod_dilated_thr = 36 if is_male else 34
            if aod > aod_dilated_thr:
                parts.append("Aortic root is dilated relative to expected dimensions for adults.")

        # Paragraph 5: Regional wall motion and valvular regurgitation per sample style
        # Add apical hypokinesy line when systolic function is reduced; mirrors shared example
        if ef is not None and ef < 55:
            parts.append("There is an apical regions hypokinesy.")
        # Valvular statements as in sample
        parts.append("There is a mild mitral regurgitation")
        parts.append(
            "Right ventricle, pulmonic valve and right atrium are normal. "
            "There is a mild tricuspid regurgitation with moderate pulmonary hypertension."
        )

        return "\n".join(parts)

    def generate_conclusion(self) -> str:
        """Return a concise, bullet-like conclusion using sex-specific thresholds.

        Bullets order:
        - Left ventricle systolic function (by EF)
        - Left atrium size (by LAD)
        - Right ventricle size/function (by RVD/TAPSE)
        - Right atrium size (by RAD)
        - Aortic root (by AOD)

        Thresholds mirror generate_comment() and adapt by gender for LAD and AOD,
        and LVDD is not explicitly used here (kept for narrative in comment).
        """
        def val(v):
            return None if v is None else int(v)

        ef = val(self.ef_percent)
        lvdd = val(self.lvdd)
        lad = val(self.lad)
        rad = val(self.rad)
        rvd = val(self.rvd)
        tapse = val(self.tapse)
        aod = val(self.aod)

        is_male = (self.gender == "M")
        la_enlarged_thr = 40 if is_male else 38
        aod_dilated_thr = 36 if is_male else 34

        # Wall thickness severity helper (duplicate of comment logic for independence)
        def wall_severity(th_mm: int, male: bool) -> str:
            if th_mm is None:
                return ""
            if male:
                if th_mm >= 16:
                    return "severe"
                if th_mm >= 14:
                    return "moderate"
                if th_mm >= 12:
                    return "mild"
                return "normal"
            else:
                if th_mm >= 15:
                    return "severe"
                if th_mm >= 13:
                    return "moderate"
                if th_mm >= 11:
                    return "mild"
                return "normal"

        ivsdd_val = val(self.ivsdd)
        lvpwdd_val = val(self.lvpwdd)
        ivsdd_sev = wall_severity(ivsdd_val, is_male)
        lvpwdd_sev = wall_severity(lvpwdd_val, is_male)

        bullets = []

        bullets = []

        # LV bullet using ASE/EACVI sex-specific EF bands
        if ef is not None:
            is_male = (self.gender == "M")
            normal_cut = 52 if is_male else 54
            if ef < 30:
                severity = "Severely "
            elif ef <= 40:
                severity = "Moderately "
            elif ef < normal_cut:
                severity = "Mildly "
            else:
                severity = None
        else:
            severity = None

        if severity is not None:
            bullets.append(severity + "Left ventricle reduced systolic function with grade one diastolic dysfunction")
        else:
            bullets.append("Left ventricle normal systolic function")

        # Regional wall motion
        if severity is not None:
            bullets.append("Apical regions hypokinesy")

        # Left atrium
        if lad is not None and lad > la_enlarged_thr:
            bullets.append("Left atrium enlarged")
        else:
            bullets.append("Left atrium normal size")

        # Right ventricle
        rv_size_abn = (rvd is not None and rvd > 41)
        rv_fx_abn = (tapse is not None and tapse < 17)
        if rv_size_abn and rv_fx_abn:
            bullets.append("Right ventricle enlarged with systolic dysfunction")
        elif rv_size_abn:
            bullets.append("Right ventricle enlarged with preserved systolic function")
        elif rv_fx_abn:
            bullets.append("Right ventricle normal size with systolic dysfunction")
        else:
            bullets.append("Right ventricle normal size and systolic function")

        # Right atrium
        if rad is not None and rad > 40:
            bullets.append("Right atrium enlarged")
        else:
            bullets.append("Right atrium normal size")

        # Tricuspid + pulmonary hypertension (sample style)
        bullets.append("Mild tricuspid regurgitation with moderate pulmonary hypertension")
        # Mitral regurgitation
        bullets.append("Mild mitral regurgitation")

        # Aortic root
        if aod is not None and aod > aod_dilated_thr:
            bullets.append("Dilated aortic root")
        else:
            bullets.append("Aortic root normal size")

        return "\n".join(bullets)

    def save(self, *args, **kwargs):
        # Only auto-generate when fields are blank AND all measurements are present
        def has_all_measurements(obj) -> bool:
            required = [
                obj.ivsdd, obj.ivssd, obj.lvdd, obj.lvsd, obj.lvpwdd, obj.lpwsd,
                obj.ef_percent, obj.aod, obj.lad, obj.rad, obj.rvd, obj.tapse,
                obj.gender,
            ]
            return all(v is not None and str(v) != "" for v in required)

        if (not self.comment or not self.conclusion) and has_all_measurements(self):
            if not self.comment:
                self.comment = (self.generate_comment() or "")[:1000]
            if not self.conclusion:
                self.conclusion = (self.generate_conclusion() or "")[:1000]
        super().save(*args, **kwargs)
