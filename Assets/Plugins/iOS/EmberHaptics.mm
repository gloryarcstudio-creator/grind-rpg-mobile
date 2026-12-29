#import <UIKit/UIKit.h>

// Короткий толчок Taptic Engine: 0 лёгкий, 1 средний, 2 сильный. Вызывается из Phone.cs.
extern "C" void EmberHaptic(int force)
{
    UIImpactFeedbackStyle style = force == 0 ? UIImpactFeedbackStyleLight : force == 1 ? UIImpactFeedbackStyleMedium : UIImpactFeedbackStyleHeavy;
    UIImpactFeedbackGenerator *generator = [[UIImpactFeedbackGenerator alloc] initWithStyle:style];
    [generator prepare];
    [generator impactOccurred];
}
