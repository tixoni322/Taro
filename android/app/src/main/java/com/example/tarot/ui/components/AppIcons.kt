package com.example.tarot.ui.components

import androidx.annotation.DrawableRes
import com.example.tarot.R

/** Авторский набор иконок Mystic Tarot (генерируется scripts/build_icons.py). */
@DrawableRes
fun spreadIconRes(apiValue: String): Int = when (apiValue) {
    "single" -> R.drawable.ic_single
    "three" -> R.drawable.ic_three
    "celtic" -> R.drawable.ic_celtic
    "horseshoe" -> R.drawable.ic_horseshoe
    "choice" -> R.drawable.ic_choice
    "yesno" -> R.drawable.ic_yesno
    "bridge" -> R.drawable.ic_bridge
    "spark" -> R.drawable.ic_spark
    "career" -> R.drawable.ic_career
    "money" -> R.drawable.ic_money
    "month" -> R.drawable.ic_month
    "open" -> R.drawable.ic_open
    else -> R.drawable.ic_logo
}

@DrawableRes
fun practiceIconRes(id: String): Int = when (id) {
    "matrix" -> R.drawable.ic_matrix
    "pythagoras" -> R.drawable.ic_pythagoras
    "fate-graph" -> R.drawable.ic_fate_graph
    "energy" -> R.drawable.ic_energy
    "destiny-number" -> R.drawable.ic_destiny_number
    "natal" -> R.drawable.ic_natal
    "transits" -> R.drawable.ic_transits
    "bazi" -> R.drawable.ic_bazi
    "iching" -> R.drawable.ic_iching
    "human-design" -> R.drawable.ic_human_design
    "hologenetics" -> R.drawable.ic_hologenetics
    "astrocart" -> R.drawable.ic_astrocart
    "three-archetypes" -> R.drawable.ic_three_archetypes
    "dreams" -> R.drawable.ic_dreams
    "book-of-fate" -> R.drawable.ic_book_of_fate
    "past-life" -> R.drawable.ic_past_life
    "names" -> R.drawable.ic_names
    else -> R.drawable.ic_logo
}
