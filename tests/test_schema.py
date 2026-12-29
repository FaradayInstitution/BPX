import copy
import re
import unittest
import warnings
from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from bpx import BPX

adapter = TypeAdapter(BPX)


class TestSchema(unittest.TestCase):
    def setUp(self) -> None:
        self.base: dict[str, Any] = {
            "Header": {
                "BPX": "1.2.0",
                "Model": "DFN",
                "Macroscopic dimensionality": 1,
            },
            "Parameterisation": {
                "Cell": {
                    "Reference temperature [K]": 299.0,
                    "Electrode area [m2]": 2.0,
                    "External surface area [m2]": 2.2,
                    "Volume [m3]": 1.0,
                    "Number of electrode pairs connected in parallel to make a cell": 1,
                    "Nominal cell capacity [A.h]": 5.0,
                    "Lower voltage cut-off [V]": 2.0,
                    "Upper voltage cut-off [V]": 4.0,
                    "Series resistance [Ohm]": 1.5,
                },
                "Electrolyte": {
                    "Cation transference number": 0.259,
                    "Conductivity [S.m-1]": 1.0,
                    "Diffusivity [m2.s-1]": ("8.794e-7 * x * x - 3.972e-6 * x + 4.862e-6"),
                    "Thermodynamic factor": 1.0,
                },
                "Negative electrode": {
                    "Particle radius [m]": 5.86e-6,
                    "Thickness [m]": 85.2e-6,
                    "Diffusivity [m2.s-1]": 3.3e-14,
                    "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                    "Conductivity [S.m-1]": 215.0,
                    "Surface area per unit volume [m-1]": 383959,
                    "Porosity": 0.25,
                    "Transport efficiency": 0.125,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 33133,
                    "Minimum stoichiometry": 0.01,
                    "Maximum stoichiometry": 0.99,
                },
                "Positive electrode": {
                    "Thickness [m]": 75.6e-6,
                    "Conductivity [S.m-1]": 0.18,
                    "Porosity": 0.335,
                    "Transport efficiency": 0.1939,
                    "Particle": {
                        "Primary": {
                            "Particle radius [m]": 5.22e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                        "Secondary": {
                            "Particle radius [m]": 10.0e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                    },
                },
                "Separator": {
                    "Thickness [m]": 1.2e-5,
                    "Porosity": 0.47,
                    "Transport efficiency": 0.3222,
                },
            },
            "State": {
                "Initial conditions": {
                    "Initial state-of-charge": 100,
                    "Initial electrolyte concentration [mol.m-3]": 1000,
                    "Initial temperature [K]": 299,
                    "Initial hysteresis state: Negative electrode": 5,
                    "Initial hysteresis state: Positive electrode": {
                        "Primary": 10,
                        "Secondary": 10,
                    },
                },
                "Thermal environment": {
                    "Ambient temperature [K]": 299,
                    "Heat transfer coefficient [W.m-2.K-1]": 10.0,
                },
            },
        }

        # SPM parameter set
        self.base_spm = {
            "Header": {
                "BPX": "1.2.0",
                "Model": "SPM",
            },
            "Parameterisation": {
                "Cell": {
                    "Reference temperature [K]": 299.0,
                    "Electrode area [m2]": 2,
                    "External surface area [m2]": 2.2,
                    "Volume [m3]": 1,
                    "Number of electrode pairs connected in parallel to make a cell": 1,
                    "Nominal cell capacity [A.h]": 5,
                    "Lower voltage cut-off [V]": 2,
                    "Upper voltage cut-off [V]": 4,
                    "Series resistance [Ohm]": 1.5,
                },
                "Negative electrode": {
                    "Particle radius [m]": 5.86e-6,
                    "Thickness [m]": 85.2e-6,
                    "Diffusivity [m2.s-1]": 3.3e-14,
                    "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                    "Surface area per unit volume [m-1]": 383959,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 33133,
                    "Minimum stoichiometry": 0.01,
                    "Maximum stoichiometry": 0.99,
                },
                "Positive electrode": {
                    "Thickness [m]": 75.6e-6,
                    "Particle": {
                        "Primary": {
                            "Particle radius [m]": 5.22e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                        "Secondary": {
                            "Particle radius [m]": 10.0e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                    },
                },
            },
            "State": {
                "Initial conditions": {
                    "Initial state-of-charge": 100,
                    "Initial electrolyte concentration [mol.m-3]": 1000,
                    "Initial temperature [K]": 299,
                    "Initial hysteresis state: Positive electrode": {
                        "Primary": 10,
                        "Secondary": 10,
                    },
                    "Initial hysteresis state: Negative electrode": 5,
                },
                "Thermal environment": {
                    "Ambient temperature [K]": 299,
                    "Heat transfer coefficient [W.m-2.K-1]": 10.0,
                },
            },
        }

        # Non-blended electrodes
        self.base_non_blended = {
            "Header": {
                "BPX": "1.2.0",
                "Model": "SPM",
            },
            "Parameterisation": {
                "Cell": {
                    "Reference temperature [K]": 299.0,
                    "Electrode area [m2]": 2.0,
                    "External surface area [m2]": 2.2,
                    "Volume [m3]": 1.0,
                    "Number of electrode pairs connected in parallel to make a cell": 1,
                    "Nominal cell capacity [A.h]": 5.0,
                    "Lower voltage cut-off [V]": 2.0,
                    "Upper voltage cut-off [V]": 4.0,
                    "Series resistance [Ohm]": 1.5,
                },
                "Negative electrode": {
                    "Particle radius [m]": 5.86e-6,
                    "Thickness [m]": 85.2e-6,
                    "Diffusivity [m2.s-1]": 3.3e-14,
                    "OCP [V]": (
                        "9.47057878e-01 * exp(-1.59418743e+02  * x) - 3.50928033e+04 + "
                        "1.64230269e-01 * tanh(-4.55509094e+01 * (x - 3.24116012e-02 )) + "
                        "3.69968491e-02 * tanh(-1.96718868e+01 * (x - 1.68334476e-01)) + "
                        "1.91517003e+04 * tanh(3.19648312e+00 * (x - 1.85139824e+00)) + "
                        "5.42448511e+04 * tanh(-3.19009848e+00 * (x - 2.01660395e+00))"
                    ),
                    "Surface area per unit volume [m-1]": 383959,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 33133,
                    "Minimum stoichiometry": 0.005504,
                    "Maximum stoichiometry": 0.75668,
                },
                "Positive electrode": {
                    "Particle radius [m]": 5.22e-6,
                    "Thickness [m]": 75.6e-6,
                    "Diffusivity [m2.s-1]": 4.0e-15,
                    "OCP [V]": (
                        "-3.04420906 * x + 10.04892207 - "
                        "0.65637536 * tanh(-4.02134095 * (x - 0.80063948)) + "
                        "4.24678547 * tanh(12.17805062 * (x - 7.57659337)) - "
                        "0.3757068 * tanh(59.33067782 * (x - 0.99784492))"
                    ),
                    "Surface area per unit volume [m-1]": 382184,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 63104.0,
                    "Minimum stoichiometry": 0.42424,
                    "Maximum stoichiometry": 0.96210,
                },
            },
            "State": {
                "Initial conditions": {
                    "Initial state-of-charge": 100,
                    "Initial electrolyte concentration [mol.m-3]": 1000,
                    "Initial temperature [K]": 299,
                    "Initial hysteresis state: Positive electrode": 10,
                    "Initial hysteresis state: Negative electrode": 5,
                },
                "Thermal environment": {
                    "Ambient temperature [K]": 299,
                    "Heat transfer coefficient [W.m-2.K-1]": 10.0,
                },
            },
        }

        # partial DFN model
        self.partial: dict[str, Any] = {
            "Header": {
                "BPX": "1.2.0",
                "Model": "Partial",
            },
            "Parameterisation": {
                "Negative electrode": {
                    "Particle radius [m]": 5.86e-6,
                    "Thickness [m]": 85.2e-6,
                    "Diffusivity [m2.s-1]": 3.3e-14,
                    "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                    "Conductivity [S.m-1]": 215.0,
                    "Surface area per unit volume [m-1]": 383959,
                    "Porosity": 0.25,
                    "Transport efficiency": 0.125,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 33133,
                    "Minimum stoichiometry": 0.01,
                    "Maximum stoichiometry": 0.99,
                },
                "Positive electrode": {
                    "Thickness [m]": 75.6e-6,
                    "Conductivity [S.m-1]": 0.18,
                    "Porosity": 0.335,
                    "Transport efficiency": 0.1939,
                    "Particle": {
                        "Primary": {
                            "Particle radius [m]": 5.22e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                        "Secondary": {
                            "Particle radius [m]": 10.0e-6,
                            "Diffusivity [m2.s-1]": 4.0e-15,
                            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                            "Surface area per unit volume [m-1]": 382184,
                            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                            "Maximum concentration [mol.m-3]": 63104.0,
                            "Minimum stoichiometry": 0.1,
                            "Maximum stoichiometry": 0.9,
                        },
                    },
                },
                "Separator": {
                    "Thickness [m]": 1.2e-5,
                    "Porosity": 0.47,
                    "Transport efficiency": 0.3222,
                },
            },
        }

    def test_simple(self) -> None:
        test = copy.deepcopy(self.base)
        adapter.validate_python(test)

    def test_simple_spme(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["Model"] = "SPMe"
        del test["Header"]["Macroscopic dimensionality"]
        adapter.validate_python(test)

    def test_simple_spm(self) -> None:
        test = copy.deepcopy(self.base_spm)
        adapter.validate_python(test)

    def test_missing_model(self) -> None:
        test = copy.deepcopy(self.base)
        del test["Header"]["Model"]
        with pytest.raises(ValidationError, match=re.escape("Model\n  Field required")):
            adapter.validate_python(test)

    def test_bad_model(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["Model"] = "Wrong model type"
        with pytest.raises(ValidationError, match="Input should be 'SPM', 'SPMe', 'DFN' or 'Partial'"):
            adapter.validate_python(test)

    def test_bad_dfn(self) -> None:
        test = copy.deepcopy(self.base_spm)
        test["Header"]["Model"] = "DFN"
        with pytest.raises(ValueError, match="Valid SPM parameter set does not correspond with"):
            adapter.validate_python(test)

    def test_bad_spme(self) -> None:
        test = copy.deepcopy(self.base_spm)
        test["Header"]["Model"] = "SPMe"
        with pytest.raises(ValueError, match="Valid SPM parameter set does not correspond with"):
            adapter.validate_python(test)

    def test_bad_spm(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["Model"] = "SPM"
        del test["Header"]["Macroscopic dimensionality"]
        with pytest.raises(ValueError, match="Valid parameter set does not correspond with"):
            adapter.validate_python(test)

    def test_table(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = {
            "x": [1.0, 2.0],
            "y": [2.3, 4.5],
        }
        adapter.validate_python(test)

    def test_bad_table(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = {
            "x": [1.0, 2.0],
            "y": [2.3],
        }
        with pytest.raises(
            ValidationError,
            match="x & y should be same length",
        ):
            adapter.validate_python(test)

    def test_function(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = "1.0 * x + 3"
        adapter.validate_python(test)

    def test_function_with_exp(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = "1.0 * exp(x) + 3"
        adapter.validate_python(test)

    def test_bad_function(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = "this is not a function"
        with pytest.raises(ValidationError):
            adapter.validate_python(test)

    def test_function_call_not_allowed(self) -> None:
        disallowed = [
            "x + 0*len(str(exec(chr(49))))",
            "eval(x)",
            "open(x)",
            "exp1(x)",
        ]
        for expr in disallowed:
            with self.subTest(expr=expr):
                test = copy.deepcopy(self.base)
                test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = expr
                with pytest.raises(ValidationError, match="Invalid Function: "):
                    adapter.validate_python(test)

    def test_function_allowed_math_calls(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = "exp(x) + tanh(x) + cosh(x)"
        obj = adapter.validate_python(test)
        pyfunct = obj.parameterisation.electrolyte.conductivity.to_python_function()
        assert pyfunct(0.0) == pytest.approx(2.0)

    def test_to_python_function(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["Conductivity [S.m-1]"] = "2.0 * x"
        obj = adapter.validate_python(test)
        funct = obj.parameterisation.electrolyte.conductivity
        pyfunct = funct.to_python_function()
        assert pyfunct(2.0) == 4.0

    def test_bad_input(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Electrolyte"]["bad"] = "this shouldn't be here"
        with pytest.raises(
            ValidationError,
            match=re.escape("Electrolyte.bad\n  Extra inputs are not permitted"),
        ) as excinfo:
            adapter.validate_python(test)

        # checks that only the relevent error is raised, not a cascade of unreleated errors
        errors = excinfo.value.errors()
        assert len(errors) == 1, f"Expected 1 error, got {len(errors)}: {errors}"

    def test_ints_preserved(self) -> None:
        test = copy.deepcopy(self.base_spm)
        obj = adapter.validate_python(test)
        assert isinstance(obj.parameterisation.cell.electrode_area, int)
        assert obj.parameterisation.cell.electrode_area == 2

    def test_validation_data(self) -> None:
        test = copy.deepcopy(self.base)
        test["Validation"] = {
            "Experiment 1": {
                "Time [s]": [0, 1000, 2000],
                "Current [A]": [-0.625, -0.625, -0.625],
                "Voltage [V]": [4.19367569, 4.1677888, 4.14976386],
                "Temperature [K]": [298.15, 298.15, 298.15],
            },
            "Experiment 2": {
                "Time [s]": [0, 1000],
                "Current [A]": [-0.625, -0.625],
                "Voltage [V]": [4.19367569, 4.1677888],
                "Temperature [K]": [298.15, 298.15],
            },
        }
        adapter.validate_python(test)

    def test_check_sto_limits_validator(self) -> None:
        warnings.filterwarnings("error")  # Treat warnings as errors
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Upper voltage cut-off [V]"] = 4.3
        test["Parameterisation"]["Cell"]["Lower voltage cut-off [V]"] = 2.5
        adapter.validate_python(test)

    def test_check_sto_limits_validator_high_voltage(self) -> None:
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Upper voltage cut-off [V]"] = 4.0
        with pytest.warns(UserWarning, match="maximum voltage computed from the STO limits"):
            adapter.validate_python(test)

    def test_check_sto_limits_validator_high_voltage_tolerance(self) -> None:
        warnings.filterwarnings("error")  # Treat warnings as errors
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Upper voltage cut-off [V]"] = 4.0
        BPX.Settings.tolerances["Voltage [V]"] = 0.25
        adapter.validate_python(test)

    def test_check_sto_limits_validator_low_voltage(self) -> None:
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Upper voltage cut-off [V]"] = 4.3
        test["Parameterisation"]["Cell"]["Lower voltage cut-off [V]"] = 3.0
        with pytest.warns(UserWarning, match="minimum voltage computed from the STO limits"):
            adapter.validate_python(test)

    def test_check_sto_limits_validator_low_voltage_tolerance(self) -> None:
        warnings.filterwarnings("error")  # Treat warnings as errors
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Lower voltage cut-off [V]"] = 3.0
        BPX.Settings.tolerances["Voltage [V]"] = 0.35
        adapter.validate_python(test)

    def test_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {
            "a": 1.0,
            "b": 2.0,
            "c": 3.0,
        }
        obj = adapter.validate_python(test)
        assert obj.parameterisation.user_defined.a == 1
        assert obj.parameterisation.user_defined.b == 2
        assert obj.parameterisation.user_defined.c == 3

    def test_user_defined_table(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {
            "a": {
                "x": [1.0, 2.0],
                "y": [2.3, 4.5],
            },
        }
        adapter.validate_python(test)

    def test_user_defined_bad_table(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {
            "a": {
                "a": [1.0, 2.0],
                "b": [2.3, 4.5],
            },
        }
        with pytest.raises(ValidationError):
            adapter.validate_python(test)

    def test_user_defined_function(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {"a": "2.0 * x"}
        adapter.validate_python(test)

    def test_user_defined_bad_function(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {"a": "this is not a function"}
        with pytest.raises(ValidationError):
            adapter.validate_python(test)

    def test_bad_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # bool not allowed type
        test["Parameterisation"]["User-defined"] = {
            "bad": True,
        }
        with pytest.raises(TypeError):
            adapter.validate_python(test)

    def test_user_defined_int(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["User-defined"] = {"foobar": 10}
        adapter.validate_python(test)

    def test_deprecated_bpx_version(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["BPX"] = 0.4
        with pytest.warns(DeprecationWarning, match="The 'bpx' field now expects the BPX semantic version as a string"):
            adapter.validate_python(test)

    def test_bad_bpx_version(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["BPX"] = "1.2.3.4"  # Invalid version format
        with pytest.raises(ValidationError, match="String should match pattern"):
            adapter.validate_python(test)

    def test_valid_nested_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Allow any arbitrary JSON as long as all the leaves are valid
        # FloatFunctionTable
        test["Parameterisation"]["User-defined"] = {
            "description": "My model",
            "My model 1": {
                "Function 1": "2.0 * x",
                "Parameter 1": 0.1,
                "coefficients": {
                    "x": [1.0, 2.0],
                    "y": [2.3, 4.5],
                },
            },
            "My model 2": {
                "Function 1": "4.0 * x",
                "Parameter 1": 0.5,
                "Parameter 2": 2,
                "coefficients": {
                    "x": [10.0, 20.0],
                    "y": [20.3, 40.5],
                },
            },
        }
        obj = adapter.validate_python(test)

        assert obj.model_dump(by_alias=True)["Parameterisation"]["User-defined"]["My model 2"]["Parameter 2"] == 2

    def test_invalid_nested_string_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Don't allow non-function strings within the user-defined structure
        test["Parameterisation"]["User-defined"] = {
            "My model 2": {
                "submodel": "Type 1",
            },
        }
        with pytest.raises(ValidationError, match="Invalid Function: "):
            adapter.validate_python(test)

    def test_invalid_nested_table_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Catch invalid tables under user-defined structure
        test["Parameterisation"]["User-defined"] = {
            "My model 2": {
                "coefficients": {
                    "a": [1.0, 2.0],
                    "b": [2.3, 4.5],
                },
            },
        }

        with pytest.raises(ValidationError, match="Field required"):
            adapter.validate_python(test)

    def test_invalid_type_nested_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Don't allow other leaf types within the user-defined structure
        test["Parameterisation"]["User-defined"] = {
            "My model 2": {
                "Is a good model": True,
            },
        }

        with pytest.raises(TypeError, match="must be of type 'FloatFunctionTable'"):
            adapter.validate_python(test)

    def test_invalid_key_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Don't allow non-string keys in user-defined
        test["Parameterisation"]["User-defined"] = {
            4: {
                "Function 1": "2.0 * x",
            },
        }

        with pytest.raises(ValidationError, match="Keys should be strings"):
            adapter.validate_python(test)

    def test_invalid_description_user_defined(self) -> None:
        test = copy.deepcopy(self.base)
        # Don't allow non-string keys in user-defined
        test["Parameterisation"]["User-defined"] = {
            "description": 5.0,
        }

        with pytest.raises(ValidationError, match="Input should be a valid string"):
            adapter.validate_python(test)

    def test_ocp_delith(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Negative electrode"]["OCP (delithiation) [V]"] = {
            "x": [0, 0.1, 1],
            "y": [1.72, 1.2, 0.06],
        }
        adapter.validate_python(test)

    def test_ocp_lith(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Negative electrode"]["OCP (lithiation) [V]"] = {
            "x": [0, 0.1, 1],
            "y": [1.72, 1.2, 0.06],
        }
        adapter.validate_python(test)

    def test_gamma_hys(self) -> None:
        test = copy.deepcopy(self.base)
        test["Parameterisation"]["Negative electrode"]["OCP hysteresis decay constant"] = 0.01
        adapter.validate_python(test)

    def test_error_state_material_no_dict(self) -> None:
        test = copy.deepcopy(self.base)
        test["State"]["Degradation"] = {
            "LLI": 10,
            "LAM: Negative electrode": 5,
            "LAM: Positive electrode": 10,
        }
        with pytest.raises(
            ValidationError,
            match=re.escape("'State.Degradation.LAM: Positive electrode' must be a dict"),
        ):
            adapter.validate_python(test)

    def test_error_state_dict_not_blended(self) -> None:
        test = copy.deepcopy(self.base_non_blended)
        test["Parameterisation"]["Cell"]["Upper voltage cut-off [V]"] = 4.3
        test["Parameterisation"]["Cell"]["Lower voltage cut-off [V]"] = 2.5
        test["State"]["Degradation"] = {
            "LLI": 10,
            "LAM: Negative electrode": 5,
            "LAM: Positive electrode": {"Material A": 10},
        }
        with pytest.raises(
            ValidationError,
            match=re.escape("'State.Degradation.LAM: Positive electrode' must be a float"),
        ):
            adapter.validate_python(test)

    def test_error_state_material_incorrect_keys(self) -> None:
        test = copy.deepcopy(self.base)
        test["State"]["Degradation"] = {
            "LLI": 10,
            "LAM: Negative electrode": 5,
            "LAM: Positive electrode": {"Primary": 10, "Bad material": 5},
        }
        with pytest.raises(
            ValidationError,
            match=re.escape("'State.Degradation.LAM: Positive electrode' keys must exactly match"),
        ):
            adapter.validate_python(test)

    def test_simple_partial_set(self) -> None:
        test = copy.deepcopy(self.partial)
        adapter.validate_python(test)

    def test_invalid_simple_partial_set(self) -> None:
        test = copy.deepcopy(self.partial)
        test["Cell"] = {"bad_field": 123}

        with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
            adapter.validate_python(test)

    def test_partial_mismatched_electrodes(self) -> None:
        test = copy.deepcopy(self.partial)
        # Replace with a valid SPM electrode
        test["Parameterisation"]["Negative electrode"] = {
            "Particle radius [m]": 5.86e-6,
            "Thickness [m]": 85.2e-6,
            "Diffusivity [m2.s-1]": 3.3e-14,
            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
            "Surface area per unit volume [m-1]": 383959,
            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
            "Maximum concentration [mol.m-3]": 33133,
            "Minimum stoichiometry": 0.01,
            "Maximum stoichiometry": 0.99,
        }

        with pytest.raises(
            ValidationError,
            match=re.escape(
                "Negative and positive electrodes must be of consistent model types. "
                "Currently types are: Positive electrode: <class 'bpx.schema.ElectrodeBlended'>, "
                "Negative electrode: <class 'bpx.schema.ElectrodeSingleSPM'>",
            ),
        ):
            adapter.validate_python(test)

        # replace with valid blended SPM electrode
        test["Parameterisation"]["Negative electrode"] = {
            "Thickness [m]": 75.6e-6,
            "Particle": {
                "Primary": {
                    "Particle radius [m]": 5.22e-6,
                    "Diffusivity [m2.s-1]": 4.0e-15,
                    "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
                    "Surface area per unit volume [m-1]": 382184,
                    "Reaction rate constant [mol.m-2.s-1]": 1e-10,
                    "Maximum concentration [mol.m-3]": 63104.0,
                    "Minimum stoichiometry": 0.1,
                    "Maximum stoichiometry": 0.9,
                },
            },
        }

        with pytest.raises(
            ValidationError,
            match=re.escape(
                "Negative and positive electrodes must be of consistent model types. "
                "Currently types are: Positive electrode: <class 'bpx.schema.ElectrodeBlended'>, "
                "Negative electrode: <class 'bpx.schema.ElectrodeBlendedSPM'>",
            ),
        ):
            adapter.validate_python(test)

    def test_partial_dfn_with_spm_electrodes(self) -> None:
        test = copy.deepcopy(self.partial)
        # Replace with one valid SPM electrode
        test["Parameterisation"]["Positive electrode"] = {
            "Particle radius [m]": 5.86e-6,
            "Thickness [m]": 85.2e-6,
            "Diffusivity [m2.s-1]": 3.3e-14,
            "OCP [V]": {"x": [0, 0.1, 1], "y": [1.72, 1.2, 0.06]},
            "Surface area per unit volume [m-1]": 383959,
            "Reaction rate constant [mol.m-2.s-1]": 1e-10,
            "Maximum concentration [mol.m-3]": 33133,
            "Minimum stoichiometry": 0.01,
            "Maximum stoichiometry": 0.99,
        }
        del test["Parameterisation"]["Negative electrode"]

        with pytest.raises(
            ValidationError,
            match=re.escape("SPM electrodes cannot be used with full model parameters ['electrolyte', 'separator']"),
        ):
            adapter.validate_python(test)

    def test_no_state_present_allowed(self) -> None:
        # State variables are optional (gh-126); a non-Partial file may omit State
        # entirely and leave the simulator to default everything.
        test = copy.deepcopy(self.base_spm)
        del test["State"]
        bpx = adapter.validate_python(test)
        assert bpx.state is None

    def test_optional_state_subsections(self) -> None:
        # The Initial conditions and Thermal environment subsections are optional.
        test = copy.deepcopy(self.base_spm)
        test["State"] = {}
        bpx = adapter.validate_python(test)
        assert bpx.state.initial_conditions is None
        assert bpx.state.thermal_environment is None

    def test_optional_electrolyte_concentration(self) -> None:
        # Initial electrolyte concentration is optional, e.g. for SPM (gh-127).
        test = copy.deepcopy(self.base_spm)
        del test["State"]["Initial conditions"]["Initial electrolyte concentration [mol.m-3]"]
        bpx = adapter.validate_python(test)
        assert bpx.state.initial_conditions.initial_electrolyte_concentration is None

    def test_optional_hysteresis_state_blended(self) -> None:
        # Hysteresis state is optional even for a blended electrode (gh-126): an
        # omitted value must not trip the per-material dict check. base_spm has a
        # blended positive electrode.
        test = copy.deepcopy(self.base_spm)
        del test["State"]["Initial conditions"]["Initial hysteresis state: Positive electrode"]
        del test["State"]["Initial conditions"]["Initial hysteresis state: Negative electrode"]
        bpx = adapter.validate_python(test)
        assert bpx.state.initial_conditions.initial_hysteresis_state_positive is None
        assert bpx.state.initial_conditions.initial_hysteresis_state_negative is None

    def test_optional_thermal_environment_fields(self) -> None:
        # Ambient temperature and heat transfer coefficient are optional (gh-126).
        test = copy.deepcopy(self.base_spm)
        del test["State"]["Thermal environment"]["Heat transfer coefficient [W.m-2.K-1]"]
        del test["State"]["Thermal environment"]["Ambient temperature [K]"]
        bpx = adapter.validate_python(test)
        assert bpx.state.thermal_environment.heat_transfer_coefficient is None
        assert bpx.state.thermal_environment.ambient_temperature is None

    def test_blended_hysteresis_keys_still_checked_when_present(self) -> None:
        # Optionality must not weaken the per-material check when a value IS given:
        # a scalar for a blended electrode is still rejected.
        test = copy.deepcopy(self.base_spm)
        test["State"]["Initial conditions"]["Initial hysteresis state: Positive electrode"] = 1.0
        with pytest.raises(ValidationError, match=re.escape("must be a dict")):
            adapter.validate_python(test)

    def test_dimensionality_defaults_to_1d(self) -> None:
        test = copy.deepcopy(self.base)
        del test["Header"]["Macroscopic dimensionality"]
        bpx = adapter.validate_python(test)
        assert bpx.header.macroscopic_dimensionality == 1

    def test_bad_dimensionality(self) -> None:
        test = copy.deepcopy(self.base)
        test["Header"]["Macroscopic dimensionality"] = 4
        with pytest.raises(ValidationError, match="Input should be 1, 2 or 3"):
            adapter.validate_python(test)

    def test_dimensionality_not_allowed_for_spm_spme(self) -> None:
        cases = {"SPMe": self.base, "SPM": self.base_spm}
        for model, base in cases.items():
            with self.subTest(model=model):
                test = copy.deepcopy(base)
                test["Header"]["Model"] = model
                test["Header"]["Macroscopic dimensionality"] = 1
                with pytest.raises(ValidationError, match="Macroscopic dimensionality not applicable"):
                    adapter.validate_python(test)

    def test_dimensionality_optional_for_partial(self) -> None:
        test = copy.deepcopy(self.partial)
        assert adapter.validate_python(test).header.macroscopic_dimensionality is None

        test = copy.deepcopy(self.partial)
        test["Header"]["Macroscopic dimensionality"] = 2
        assert adapter.validate_python(test).header.macroscopic_dimensionality == 2

    def test_round_trip_exclude_none(self) -> None:
        for base in [self.base, self.base_spm, self.partial]:
            obj = adapter.validate_python(copy.deepcopy(base))
            adapter.validate_python(obj.model_dump(by_alias=True, exclude_none=True))


if __name__ == "__main__":
    unittest.main()
