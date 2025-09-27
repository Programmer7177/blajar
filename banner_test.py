# Test banner stack logic
banner_stack = []

# Add banners
banner_stack.append(2)  # S 2
print(f"After S 2: {banner_stack}")

banner_stack.append(4)  # S 4  
print(f"After S 4: {banner_stack}")

# First aspiration attempt
banner = banner_stack.pop()
print(f"First aspiration takes banner: {banner}, stack: {banner_stack}")

# Second aspiration attempt
banner = banner_stack.pop()
print(f"Second aspiration takes banner: {banner}, stack: {banner_stack}")

# Third aspiration attempt
if banner_stack:
    banner = banner_stack.pop()
    print(f"Third aspiration takes banner: {banner}, stack: {banner_stack}")
else:
    print("Third aspiration: no banners available")