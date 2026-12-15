"""Mutant catalogue for the controlled mutation experiment.

Each mutant is ONE textual change on ONE line of the corrected implementation
(git tag `corrected`). Operators:
  ROR  relational operator replacement     AOR  arithmetic operator replacement
  BOR  Boolean / logical operator change   CR   constant replacement
`equivalent` holds a justification only when the mutant was proven equivalent
by reasoning about the code; a surviving mutant is never assumed equivalent.
"""

MUTANTS = [
    # id,   file,                   line, original,                        mutated,                           operator
    ("M01", "bookstore/pricing.py",  2, "if subtotal < 0:",                "if subtotal <= 0:",               "ROR"),
    ("M02", "bookstore/pricing.py",  4, "subtotal >= 10000",               "subtotal > 10000",                "ROR"),
    ("M03", "bookstore/pricing.py",  4, "if premium and subtotal",         "if premium or subtotal",          "BOR"),
    ("M04", "bookstore/pricing.py",  5, "return 15",                       "return 10",                       "CR"),
    ("M05", "bookstore/pricing.py",  8, "if coupon:",                      "if coupon or premium:",           "BOR"),
    ("M06", "bookstore/pricing.py", 14, "if subtotal < 0:",                "if subtotal <= 0:",               "ROR"),
    ("M07", "bookstore/pricing.py", 16, "subtotal >= 15000",               "subtotal > 15000",                "ROR"),
    ("M08", "bookstore/pricing.py", 16, "subtotal >= 15000",               "subtotal >= 10000",               "CR"),
    ("M09", "bookstore/pricing.py", 18, "if premium:",                     "if not premium:",                 "BOR"),
    ("M10", "bookstore/pricing.py", 21, "return 1500",                     "return 1000",                     "CR"),
    ("M11", "bookstore/pricing.py", 26, "// 100",                          "/ 100",                           "AOR"),
    ("M12", "bookstore/pricing.py", 27, "subtotal - discount",             "subtotal + discount",             "AOR"),
    ("M13", "bookstore/orders.py",  12, "quantity <= 0",                   "quantity < 0",                    "ROR"),
    ("M14", "bookstore/orders.py",  12, "or unit_price <= 0",              "and unit_price <= 0",             "BOR"),
    ("M15", "bookstore/orders.py",  14, "if quantity > self.stock[sku]:",  "if quantity >= self.stock[sku]:", "ROR"),
    ("M16", "bookstore/orders.py",  17, "self.stock[sku] -= quantity",     "self.stock[sku] += quantity",     "AOR"),
    ("M17", "bookstore/orders.py",  17, "self.stock[sku] -= quantity",     "self.stock['A'] -= quantity",     "CR"),
    ("M18", "bookstore/orders.py",  24, "if order['status'] != 'PLACED':", "if order['status'] == 'PLACED':", "ROR"),
    ("M19", "bookstore/orders.py",  30, "if order['status'] != 'PLACED':", "if order['status'] == 'PLACED':", "ROR"),
    ("M20", "bookstore/orders.py",  32, "+= order['quantity']",            "+= 2",                            "CR"),
]

EQUIVALENT = {
    "M05": ("Line 8 is reached only when line 6 `if premium:` was False, so "
            "`premium` is always False there and `coupon or premium` == `coupon` "
            "for every input. No test can distinguish it."),
}
