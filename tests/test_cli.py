from tool_skill_template.cli import main


def test_main_prints_greeting(capsys):
    main()

    assert capsys.readouterr().out == "Hello from tool-skill-template!\n"
