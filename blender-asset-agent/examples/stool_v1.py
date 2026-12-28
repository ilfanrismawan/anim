# Iteration 1 of a "small wooden stool" — deliberately flawed to exercise the feedback loop:
# the legs start 2 cm above the ground and the foot ring has no material.
import am3d

root = am3d.new_asset("Stool")
wood = am3d.mat_wood()
seat_h = 0.45
am3d.cylinder("Seat", 0.17, 0.035, loc=(0, 0, seat_h), mat=wood, bevel=0.004)
for i, (x, y) in enumerate([(0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)]):
    am3d.rod(f"Leg{i}", (x * 1.25, y * 1.25, 0.02), (x, y, seat_h - 0.02), 0.016, mat=wood)
am3d.torus("FootRing", 0.135, 0.008, loc=(0, 0, 0.16))
am3d.finish()
