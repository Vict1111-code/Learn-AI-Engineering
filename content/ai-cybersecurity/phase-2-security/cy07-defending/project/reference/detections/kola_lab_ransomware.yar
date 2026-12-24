// Two families of traces from the Kola Pharmacy lab. The samples are made up and harmless.

rule KolaLab_RansomNote
{
    meta:
        description = "The note that the lab ransomware leaves on the desktop"
        author = "Kola Pharmacy IT"
    strings:
        $headline = "YOUR FILES ARE LOCKED" nocase
        $ending = "end in .locked" nocase
        $id = "Your ID: K-"
        $threat = "Do not call the police" nocase
    condition:
        filesize < 10KB and 3 of them
}

rule KolaLab_LoaderConfig
{
    meta:
        description = "The loader of the lab: its own header and the settings that it carries"
        author = "Kola Pharmacy IT"
    strings:
        $magic = { 4B 4C 41 42 01 00 }
        $c_beacon = "beacon="
        $c_ext = "ext=.locked"
        $c_note = "note=READ_ME_TO_RECOVER"
        $c_task = "task=/sc minute"
    condition:
        $magic and 3 of ($c_*)
}
