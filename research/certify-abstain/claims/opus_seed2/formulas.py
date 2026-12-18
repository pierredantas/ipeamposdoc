import json
U = "UNSUPPORTED"
def h(v):
    s = str(v); d = len(s.split(".")[1]) if "." in s else 0
    return repr(0.5 * 10 ** -d) if d else "0.5"
def lit(v):
    s = str(v); return s if "." in s else s + ".0"
def ap(x, v): return f"(approx {x} {lit(v)} {h(v)})"
def C(t): return f"(define-fun CLAIM () Bool {t})"
def L(body): return f"(lambda ((r Int)) {body})"
def avg_if(p, f): return f"(/ (sumif {L(p)} {L(f)}) (to_real (countif {L(p)})))"
def ex(body): return f"(exists ((r Int)) (and (<= 1 r n_rows) {body}))"
def top(col, cond=""):
    return f"(forall ((s Int)) (=> (<= 1 s n_rows) (<= (col_{col} s) (col_{col} r))))"
A, B = {}, {}
def both(k, a, b=None): A[k] = a; B[k] = b if b is not None else a

years = " ".join(f'(= (col_year r) "{y}")' for y in range(2000, 2011))
for k, v in (("k01", "26625.45"), ("k47", "12780.22")):
    both(k, U, C(ap(avg_if(f"(or {years})", "(to_real (col_indians_admitted r))"), v)))
for k, v in (("k02", "one"), ("k40", "three")):
    both(k, C(ex(f'(= (col_series r) "{v}") {top("average_viewers_millions")}')))
for k, v in (("k03", 35716), ("k12", 35715)):
    both(k, C(ex(f"(= (col_year r) 2005) (= (+ (col_indians_admitted r) (col_pakistanis_admitted r)) {v})")))
for k, v in (("k04", 1985), ("k57", 1984)):
    m = lambda x: f"(- (col_crude_birth_rate_per_1000 {x}) (col_crude_death_rate_per_1000 {x}))"
    both(k, U, C(ex(f"(= (col_unnamed_0 r) {v}) (forall ((s Int)) (=> (<= 1 s n_rows) (<= {m('s')} {m('r')})))")))
for k in ("k05", "k16"):
    both(k, U, U)
for k, v in (("k06", "1.76"), ("k54", "1.73")):
    p = '(or (str.contains (col_timeslot r) "tuesday") (str.contains (col_air_date r) "tuesday"))'
    both(k, U, C(ap(avg_if(p, "(col_rating r)"), v)))
for k, v in (("k07", 4), ("k22", 2)):
    both(k, U, C(f"(= (countif {L('(> (col_july_1_2013_projection r) 50000000.0)')}) {v})"))
for k, v in (("k08", 75932), ("k29", 75934)):
    both(k, U, C(f"(= (sumif {L('(= (col_year r) 2004)')} {L('(to_real (col_mintage r))')}) {lit(v)})"))
for k, v in (("k09", "52.79"), ("k30", "51.73")):
    both(k, U, C(ap(avg_if('(not (= (col_language r) "english"))', "(to_real (col_points r))"), v)))
for k, v in (("k10", "anthony hines"), ("k21", "jerel myers")):
    both(k, C(ex(f'(= (col_player r) "{v}") (= (col_avg r) "11.4")')))
for k, v in (("k11", 113900), ("k58", 113898)):
    p = '(or (= (col_industry r) "healthcare") (= (col_industry r) "education"))'
    both(k, U, C(f"(= (sumif {L(p)} {L('(to_real (col_2012_employees_total r))')}) {lit(v)})"))
for k, v in (("k13", "69.75"), ("k59", "33.48")):
    both(k, C(f"(= avg_progressive_conservative {v})"), C(ap("avg_progressive_conservative", v)))
for k, v in (("k14", 1), ("k23", 3)):
    both(k, U, C(f"(= (countif {L('(> (col_r_km r) 180.0)')}) {v})"))
for k, v in (("k15", "206.97"), ("k26", "211.19")):
    p = "(and (> (col_area_km_2 r) 700.0) (> (col_human_development_index_2000 r) 0.7))"
    both(k, U, C(ap(avg_if(p, "(col_population_density_km_2 r)"), v)))
for k, v in (("k17", 9538), ("k60", 4769)):
    p = '(and (= (col_region r) "cusco") (> (col_elevation_m r) 4700))'
    both(k, U, C(ap(avg_if(p, "(to_real (col_elevation_m r))"), v)))
for k, v in (("k18", 2), ("k31", 4)):
    both(k, U, C(f"(= (countif {L('(>= (col_magnitude r) 6.5)')}) {v})"))
for k, v in (("k19", "9.266"), ("k51", "14.084")):
    both(k, C(ex(f'(= (col_country r) "texas") (= (col_average r) {v})')), C(ex(f'(= (col_country r) "texas") {ap("(col_average r)", v)}')))
for k, v in (("k20", 8), ("k25", 16)):
    p = '(and (= (col_builder r) "brighton") (str.contains (col_whenbuilt r) "1948"))'
    both(k, U, C(f"(= (countif {L(p)}) {v})"))
for k, v in (("k24", 4), ("k38", 8)):
    both(k, C(f'(= (count_industry "banking") {v})'))
for k, v in (("k27", "27.33"), ("k33", "13.12")):
    both(k, U, C(ap(f"(- (to_real max_points) {avg_if('(<= (col_place r) 3)', '(to_real (col_points r))')})", v)))
for k, v in (("k28", 2), ("k37", 1)):
    cols = ["quillacollo", "sipe_sipe", "tiquipaya", "vinto", "colcapirhua"]
    s = " ".join(f"(ite (>= (col_{c}_municipality r) 40000) 1 0)" for c in cols)
    both(k, C(ex(f'(= (col_language r) "spanish") (= (+ {s}) {v})')))
for k, v in (("k32", "570.6"), ("k48", "582.2")):
    d = "(- (col_depth_km r) (col_depth_km s))"
    body = (f"(exists ((r Int) (s Int)) (and (<= 1 r n_rows) (<= 1 s n_rows) "
            f"(forall ((t Int)) (=> (<= 1 t n_rows) (and (<= (col_magnitude t) (col_magnitude r)) (>= (col_magnitude t) (col_magnitude s))))) "
            f"{ap(f'(ite (>= {d} 0.0) {d} (- {d}))', v)}))")
    both(k, U, C(body))
for k, v in (("k34", "great britain"), ("k50", "china")):
    both(k, C(ex(f'(= (col_nation r) "{v}") (= (col_silver r) 30)')))
for k, v in (("k35", "48.25"), ("k41", "23.16")):
    q = lambda x, y: f'(= (col_team {x}) "honda") (= (col_class {x}) "125cc") (= (col_year {x}) {y})'
    body = (f"(exists ((r Int) (s Int)) (and (<= 1 r n_rows) (<= 1 s n_rows) {q('r', 1994)} {q('s', 1998)} "
            f"{ap('(/ (to_real (- (col_points s) (col_points r))) 4.0)', v)}))")
    both(k, U, C(body))
for k, v in (("k36", 2), ("k52", 0)):
    body = (f'(exists ((r Int) (s Int)) (and (<= 1 r n_rows) (<= 1 s n_rows) (= (col_member_countries r) "west germany") '
            f'(= (col_member_countries s) "france") (= (+ (- (col_gdp_per_capita_us s) (col_gdp_per_capita_us r)) 1) {v})))')
    both(k, U, C(body))
for k, v in (("k39", "bolivia"), ("k53", "chile")):
    both(k, C(ex(f'(= (col_nation r) "{v}") (= (col_gold r) 4) (= (col_rank r) "4")')))
for k, v in (("k42", "orion bus industries v"), ("k49", "mci 102dl3")):
    both(k, C(ex(f'(= (col_make_and_model r) "{v}") {top("quantity")}')))
for k, v in (("k43", 475), ("k44", 477)):
    p = '(and (str.contains (col_month r) "1944") (or (str.contains (col_month r) "may") (str.contains (col_month r) "june") (str.contains (col_month r) "july") (str.contains (col_month r) "august")))'
    both(k, U, C(f"(= (sumif {L(p)} {L('(to_real (+ (col_m36 r) (col_m36b1 r) (col_m36b2 r)))')}) {lit(v)})"))
for k, v in (("k45", 272), ("k55", 136)):
    both(k, C(ex(f'(= (col_club r) "llandeilo rfc") (= (col_tries_for r) {v})')))
for k, v in (("k46", 1910), ("k56", 2865)):
    cnt = lambda y: f'(countif (lambda ((u Int)) (and (= (col_class u) "10br") (= (col_year u) {y}))))'
    body = ex(f'(= (col_class r) "10br") (= (col_year r) {v}) (forall ((s Int)) (=> (and (<= 1 s n_rows) (= (col_class s) "10br")) (<= {cnt("(col_year s)")} {cnt(v)})))')
    both(k, U, C(body))
assert len(A) == len(B) == 60
json.dump({"A": A, "B": B}, open("formulas.json", "w"), indent=0)
print(sum(v != U for v in A.values()), sum(v != U for v in B.values()))
