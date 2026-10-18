#!/usr/bin/env python3
"""Regression coverage for Earth formables becoming available in Middle-earth."""
import re

from m2_quarantine import disable_formable_countries, top_level_block_headers, formable_predicate_blocks
from pdxlint import balanced_script


def main():
    source = '''# Broken stand-in geography made this empty potential accept Gondor.
HIN_f = { potential = { } allow = { } tag = HIN
    sub_continents = { me_gondor_subcontinent }
}
    MISSING_f = { tag = MIS }
NESTED_f = {
    potential = { OR = { always = yes note = "brace } potential = {" } }
    allow = { # ignored closing brace }
        always = yes
        has_variable = retained_formation_discount
    }
    form_effect = { custom_tooltip = "keep this { literal" }
}
'''
    result = disable_formable_countries(source)
    assert [key for key, _ in top_level_block_headers(result)] == ['HIN_f', 'MISSING_f', 'NESTED_f']
    predicates = formable_predicate_blocks(result)
    assert len(predicates) == 6
    assert {(key, field) for key, field, *_ in predicates} == {
        (key, field) for key in ('HIN_f', 'MISSING_f', 'NESTED_f') for field in ('potential', 'allow')}
    for _, _, _, opening, end in predicates:
        assert result[opening:end - 1].split('AND', 1)[0].strip() == 'always = no'
    assert 'has_variable = retained_formation_discount' in result
    assert balanced_script(result)[0]
    assert 'tag = HIN' in result and 'me_gondor_subcontinent' in result
    assert 'form_effect = { custom_tooltip = "keep this { literal" }' in result
    assert len(formable_predicate_blocks(disable_formable_countries(result))) == 6
    try:
        disable_formable_countries('BROKEN_f = { potential = { }')
    except ValueError:
        pass
    else:
        raise AssertionError('Unbalanced retail input must fail closed')
    print('test_m2_quarantine: PASS (empty, absent, inline and nested predicates; registry retained)')


if __name__ == '__main__':
    main()
