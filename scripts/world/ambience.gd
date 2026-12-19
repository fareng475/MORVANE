extends Node
## Looping wind and city ambience (non-positional beds).

const BEDS := [
	["res://assets/audio/ambient/wind_loop.ogg", -9.0],
	["res://assets/audio/ambient/city_ambience_loop.ogg", -13.0],
]

func _ready() -> void:
	for bed in BEDS:
		var stream := load(bed[0]) as AudioStreamOggVorbis
		if stream == null:
			push_warning("Ambience: missing " + str(bed[0]))
			continue
		stream.loop = true
		var p := AudioStreamPlayer.new()
		p.stream = stream
		p.volume_db = bed[1]
		add_child(p)
		p.play()
