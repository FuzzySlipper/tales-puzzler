// Connected-group crafting recipes. One board_groups query feeds all recipes.

type RecipeCounter = "planted" | "wood_bundles" | "berry_baskets";

interface GroupRecipe {
    ingredient: string;
    size: number;
    idPrefix: string;
    kind: string;
    name: string;
    tags: string[];
    sprite: Ids["asset"];
    counter: RecipeCounter;
    uiField?: "ui_planted";
    campaignVariable?: "road-cover:planted";
    message: string;
}

const GROUP_RECIPES: GroupRecipe[] = [
    {
        ingredient: "acorn",
        size: 3,
        idPrefix: "sapling_",
        kind: "sapling",
        name: "Sapling",
        tags: ["plant", "wood", "liftable", "sapling"],
        sprite: "road-art:prop_sapling",
        counter: "planted",
        uiField: "ui_planted",
        campaignVariable: "road-cover:planted",
        message: "Three acorns take root and become a sapling."
    },
    {
        ingredient: "fallen_branch",
        size: 2,
        idPrefix: "wood_bundle_",
        kind: "wood_bundle",
        name: "Wood Bundle",
        tags: ["wood", "bundle", "liftable"],
        sprite: "road-art:prop_wood_bundle",
        counter: "wood_bundles",
        message: "Two fallen branches are bound into a Wood Bundle."
    },
    {
        ingredient: "berry_bush",
        size: 2,
        idPrefix: "berry_basket_",
        kind: "berry_basket",
        name: "Berry Basket",
        tags: ["berry", "basket", "food", "liftable"],
        sprite: "road-art:prop_berry_basket",
        counter: "berry_baskets",
        message: "Two berry bushes are gathered into a Berry Basket."
    }
];

function applyGroupRecipes(state: State): boolean {
    const groups = board_groups("", 2);
    for (const recipe of GROUP_RECIPES) {
        const group = groups.find((candidate) =>
            candidate.key === recipe.ingredient && candidate.count >= recipe.size);
        if (!group) {
            continue;
        }
        const anchor = group.cells[0];
        if (!anchor) {
            return false;
        }
        for (const id of group.ids.slice(0, recipe.size)) {
            op({ op: "destroy_object", id });
        }
        const next = Number(state[recipe.counter]) + 1;
        op({
            op: "spawn_object",
            id: recipe.idPrefix + String(next),
            kind: recipe.kind,
            name: recipe.name,
            at: [anchor.x, anchor.y],
            blocking: true,
            movable: true,
            tags: recipe.tags,
            sprite: recipe.sprite
        });
        set(recipe.counter, next);
        if (recipe.uiField) {
            set(recipe.uiField, next);
        }
        if (recipe.campaignVariable) {
            op({
                op: "set_variable",
                variable: recipe.campaignVariable,
                value: next
            });
        }
        say(recipe.message);
    }
    return true;
}

