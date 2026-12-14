from decimal import Decimal as D

gross_loss = D("8")  # million, measured as a positive adverse magnitude
recognised_tax_rate = D("0.25")
limit = D("5")
net_loss = gross_loss * (1 - recognised_tax_rate)
headroom = limit - net_loss
utilisation = 100 * net_loss / limit
assert (net_loss, headroom, utilisation) == (6, -1, 120)
print(f"Loss {net_loss:.2f}m; headroom {headroom:.2f}m; utilisation {utilisation:.0f}%")
