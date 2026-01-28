from spec_rules.specification import spec_rule
@spec_rule(description="Number is even")
def is_even(x: int) -> bool:
    return x % 2 == 0

@spec_rule(description="Number is less than 10")
def is_small(x: int) -> bool:
    return x < 10

@spec_rule(name="is_adult",description="Person is 18 or older")
def is_adult(age: int) -> bool:
    return age >= 18

@spec_rule(description="VIP customer")
def is_vip(score: int) -> bool:
    return score >= 90

@spec_rule(description="Premium customer")
def is_premium(score: int) -> bool:
    return score >= 70

@spec_rule(description="Regular customer")
def is_regular(score: int) -> bool:
    return score >= 50


@spec_rule(description="Is positive number")
def is_positive_number(x:int) -> bool:
    return  x > 0


@spec_rule(name="is_adult", description="Person is 18 or older")
def check_age(age: int) -> bool:
    return age >= 18

@spec_rule(name="is_positive", description="Number is positive")
def check_positive(x: int) -> bool:
    return x > 0

@spec_rule(name="is_even", description="Number is even")
def check_even(x: int) -> bool:
    return x % 2 == 0